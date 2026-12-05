from AlgorithmImports import *
import io
import json
from inventory_lasso import InventoryLassoStudy, symbol_from_id


def save_cloud_dataset(qb,study):
    prefix=f"barbara-ml/{Globals.project_id}/dataset"
    for row in study.manifest:
        if row["acronym"] in study.added_inventory:
            row["status"]="COMPUTED_QC_PRICE_ADAPTATION"
            row["source"]="QC adjusted daily history with completed prior-month observations"
    qb.object_store.save(prefix+"_panel.csv",study.panel.to_csv(index=False))
    qb.object_store.save(prefix+"_opens.csv",study.daily_opens.to_csv())
    qb.object_store.save(prefix+"_closes.csv",study.daily_closes.to_csv())
    qb.object_store.save(prefix+"_ff.csv",study.ff_daily.to_csv())
    qb.object_store.save(prefix+"_metadata.json",json.dumps({"features":study.features,
        "symbols":list(study.symbols),"manifest":study.manifest,"added_inventory":study.added_inventory}))
    print("CLOUD_DATASET_CHECKPOINT_SAVED")


def load_cloud_dataset(qb, source_project=None):
    project_id=source_project or Globals.project_id
    prefix=f"barbara-ml/{project_id}/dataset"
    required=[prefix+s for s in ("_panel.csv","_opens.csv","_closes.csv","_metadata.json")]
    if not all(qb.object_store.contains_key(k) for k in required):
        raise ValueError("Dataset checkpoint missing; execute initial preparation")
    metadata=json.loads(qb.object_store.read(prefix+"_metadata.json"))
    study=InventoryLassoStudy.__new__(InventoryLassoStudy)
    study.qb=qb
    study.spy=qb.add_equity("SPY",Resolution.DAILY).symbol
    study.features=metadata["features"]
    study.symbols={k:symbol_from_id(k) for k in metadata["symbols"]}
    study.manifest=metadata["manifest"]
    study.added_inventory=metadata["added_inventory"]
    study.panel=pd.read_csv(io.StringIO(qb.object_store.read(prefix+"_panel.csv")),
                            parse_dates=["signal","label_end"])
    for name in ("month","formation_month"):
        study.panel[name]=pd.PeriodIndex(study.panel[name],freq="M")
    study.daily_opens=pd.read_csv(io.StringIO(qb.object_store.read(prefix+"_opens.csv")),index_col=0,parse_dates=True)
    study.daily_closes=pd.read_csv(io.StringIO(qb.object_store.read(prefix+"_closes.csv")),index_col=0,parse_dates=True)
    study.ff_daily=pd.read_csv(io.StringIO(qb.object_store.read(prefix+"_ff.csv")),index_col=0,parse_dates=True)
    study._predictions={}
    study.prediction_audit={}
    return study
