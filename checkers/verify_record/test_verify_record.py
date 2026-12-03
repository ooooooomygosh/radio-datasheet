from pathlib import Path
import tempfile
import unittest

import numpy as np

from checks import Record, calibrate, checked_profile
from verify_record import monitor, prose_sheet, report


class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.angles = np.arange(181.)
        centres = np.linspace(45,135,64)
        raw = .001+np.exp(-((self.angles-centres[:,None])/4)**2)
        self.archive = dict(samples=raw,angles=self.angles)
        self.sheet = dict(receiver="fixture",site="lab",column_to_row=list(range(64)),
                          response_unit="power",angle_sign=1,angle_offset=0,report_encoding="continuous")
        self.rec = Record(self.sheet,self.archive)
        self.b = np.linspace(-40,40,40)
        self.x = np.stack([np.interp(90-self.b,self.angles,r) for r in raw],1)

    def test_format_and_missing_heading(self):
        self.sheet["report_encoding"] = "q2"
        rec = Record(self.sheet,self.archive)
        r = report(rec,self.x,None,None)
        self.assertEqual(r["items"]["report_encoding"]["verdict"],"inconsistent")
        self.assertEqual(r["items"]["index_offset"]["verdict"],"cannot_tell")
        self.assertIn("independent",r["items"]["index_offset"]["reason"])
        flat = report(rec,np.ones((5,64)),None,None)
        self.assertEqual(flat["items"]["report_encoding"]["verdict"],"cannot_tell")
        grid = 10**(-2*np.arange(64)[None,:]/10)
        self.assertEqual(report(rec,grid,None,None)["items"]["report_encoding"]["verdict"],"consistent")

    def test_independent_offset_and_calibration_identity(self):
        self.sheet.update(independent_heading=True,heading_error_deg=.1)
        good = Record(self.sheet,self.archive)
        prof = calibrate(good,good.features(self.x,self.b),20)
        self.sheet["column_to_row"] = list(range(1,64))+[63]
        shifted = Record(self.sheet,self.archive)
        result = report(shifted,self.x[::2],self.b[::2],prof)
        self.assertEqual(result["items"]["index_offset"]["verdict"],"inconsistent")
        self.sheet["heading_error_deg"] = 3
        ambiguous = Record(self.sheet,self.archive)
        self.assertEqual(report(ambiguous,self.x[::2],self.b[::2],prof)["items"]["index_offset"]["verdict"],"cannot_tell")
        self.sheet["receiver"] = "other"
        with self.assertRaises(ValueError):
            checked_profile(prof,Record(self.sheet,self.archive),20)
        with self.assertRaises(ValueError):
            checked_profile(prof,good,5)

    def test_injection_and_input_validation(self):
        prof = calibrate(self.rec,self.rec.features(self.x,self.b),20)
        self.sheet["column_to_row"].reverse()
        rev = Record(self.sheet,self.archive)
        out = report(rev,self.x[::2],self.b[::2],prof)
        self.assertEqual(out["items"]["index_map"]["verdict"],"inconsistent")
        self.assertEqual(out["n"],20)
        with self.assertRaises(ValueError):
            report(self.rec,np.zeros((5,64)),None,None)
        with self.assertRaises(ValueError):
            report(self.rec,self.x,np.zeros(2),None)
        with self.assertRaises(ValueError):
            calibrate(self.rec,self.rec.features(self.x),len(self.x))

    def test_relative_only(self):
        prof = calibrate(self.rec,self.rec.features(self.x),10)
        out = report(self.rec,self.x[:10],None,prof)["items"]
        self.assertEqual(out["index_map"]["evidence"]["relative_16nn"]["n"],10)
        self.assertEqual(out["response_unit"]["verdict"],"cannot_tell")

    def test_documentary_format(self):
        out = prose_sheet({"report_format":{"quantization_step_db":2}},self.x)
        self.assertEqual(out["verdict"],"inconsistent")
        self.assertEqual(out["items"]["index_offset"]["verdict"],"cannot_tell")

    def test_optional_monitor(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"telemetry.npz"
            for lift,expected in [(1,"consistent"),(-1,"inconsistent")]:
                np.savez(path,lift=np.full(5,lift),predicted_lift=np.ones(5),
                         reference_lift=np.ones(40),reference_prediction=np.ones(40))
                self.assertEqual(monitor(path)["verdict"],expected)


if __name__=="__main__":
    unittest.main()
