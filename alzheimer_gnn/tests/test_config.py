from alzheimer_gnn.config import ROOT,COLS,FEATURES,TARGETS

def test_config():
    assert (ROOT/'data/raw').is_dir() and (ROOT/'alzheimer_gnn/setup.py').is_file()
    assert len(COLS)==16 and len(FEATURES)==32 and len(TARGETS)==2
    assert not {'ST29SV','ST88SV'} & set(COLS)
