"""Run from the repository root with python tests/dashboard_smoke.py."""
from pathlib import Path
from streamlit.testing.v1 import AppTest

app = AppTest.from_file(str(Path("dashboard/app.py").resolve()), default_timeout=180).run()


def widget(group, label):
    return next(w for w in group if w.label == label)


def go(name):
    radio = app.sidebar.radio[0]
    radio.set_value(next(x for x in radio.options if x.startswith(name))).run()
    assert not app.exception, app.exception
    print(name, [m.value for m in app.metric], flush=True)


go("Overview")
go("Compare hours")
assert "9.72" in app.metric[0].value and "18.40" in app.metric[1].value
widget(app.radio, "Payment").set_value("Cash").run()
assert "12.80" in app.metric[0].value
if app.slider:
    app.slider[0].set_value((0.,0.)).run()
    assert app.warning and not app.exception
    app.slider[0].set_value((2.,3.))
    widget(app.selectbox, "Day type").set_value("Weekend").run()
    assert len(app.metric) == 2
go("Matched routes")
assert app.metric[0].value == "73"
widget(app.selectbox,"Origin").select_index(1).run()
assert 0 < int(app.metric[0].value) < 73
for name in ["RQ1","RQ3","RQ4","RQ5"]:
    go(name)
assert any("Within limits" in x.value for x in app.markdown)
widget(app.selectbox,"Miles · lower edge included").set_value("5-8").run()
assert any("Flag for review" in x.value for x in app.markdown)
widget(app.selectbox,"Method").set_value("Cash")
widget(app.selectbox,"Miles · lower edge included").set_value("40+").run()
assert app.info
go("RQ2")
app.selectbox[0].select_index(2).run()
assert app.metric[0].value == "Upper East Side South"
if app.slider:
    widget(app.radio,"Days").set_value("Weekend")
    widget(app.radio,"Map endpoint").set_value("Drop-off")
    app.slider[0].set_value((8,9)).run()
    assert "129,160" in [m.value for m in app.metric]
assert not app.exception


go("Evidence")
assert "10.7125" in app.metric[0].value
widget(app.radio, "Median gap").set_value("USD").run()
assert "6.3000 to 6.3000" in app.metric[0].value
for mode, rows in [("Complete weeks",8), ("Daily tests",7), ("Source tables",20)]:
    widget(app.radio,"Analysis").set_value(mode).run()
    assert not app.exception and len(app.dataframe[0].value) == rows
print("Evidence checks passed.")
