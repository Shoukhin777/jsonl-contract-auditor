# Created and owned by Shoukhin.
import io
import unittest
from tool import audit,MAX_LINE
SCHEMA={"fields":{"n":{"type":"integer"},"ok":{"type":"boolean","required":False}}}
def run(data,schema=SCHEMA,cap=25):
    return audit(io.BytesIO(data),schema,cap)
class Tests(unittest.TestCase):
    def test_good(self):
        r=run(b'{"n":3}\n\n{"n":-2,"ok":true}\n')
        self.assertEqual((r["valid_records"],r["blank_lines"],r["invalid_records"]),(2,1,0))
    def test_types(self):
        r=run(b'{"n":true}\n{"n":1.0}\n{"n":1,"ok":1}\n')
        self.assertEqual(r["error_counts"],{"type_mismatch":3})
    def test_fields(self):
        r=run(b'{}\n{"n":2,"x":"private-example"}\n[]\n')
        self.assertEqual(r["error_counts"],{"extra_field":1,"missing_required":1,"not_object":1})
        self.assertNotIn("private-example",str(r))
    def test_invalid_json(self):
        r=run(b'{"n":1,"n":2}\n{"n":NaN}\n{"n":1e999}\n\xff\n{"n":1,"x":{"a":1,"a":2}}\n')
        self.assertEqual(r["error_counts"],{"invalid_json":5})
    def test_cap(self):
        r=run(b'bad\nbad\nbad\n',cap=1)
        self.assertEqual(r["diagnostics"],[{"line":1,"code":"invalid_json"}])
        self.assertEqual(r["diagnostics_omitted"],2)
    def test_long_line(self):
        r=run(b'x'*(MAX_LINE+50)+b'\n{"n":3}\n')
        self.assertEqual((r["physical_lines"],r["valid_records"],r["error_counts"]),(2,1,{"line_too_long":1}))
    def test_allow_extra(self):
        self.assertEqual(run(b'{"n":1,"x":2}',{**SCHEMA,"allow_extra":True})["valid_records"],1)
    def test_bad_contract(self):
        for s in ({},{"fields":{"x":{"type":"weird"}}},{"fields":{"x":{"type":[]}}},{"fields":{"x":{"type":"integer","required":1}}}):
            with self.assertRaises(ValueError): run(b'',s)
