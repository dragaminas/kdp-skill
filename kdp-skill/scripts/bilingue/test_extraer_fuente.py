import unittest

from extraer_fuente import extraer_bloques

XHTML = ('<body><p class="para0">�</p><p class="para0"><span>EL LIBRO</span></p>'
         '<p class="para0 capitulo" id="cap-i"><span>I</span></p>'
         '<p class="para1"><span>Pap&#225; no lloraba.</span></p>'
         '<p style="x"><img src="../images/ilustracion-1.png" alt="El sillón" /></p>'
         '<p class="para1"><span>—¿Dónde está?</span></p>'
         '<p class="para0 capitulo"><span>II</span></p><p class="para1">Otro.</p></body>')


class ExtraerBloques(unittest.TestCase):
    def test_bloques_en_orden_con_ids(self):
        b = extraer_bloques(XHTML)
        self.assertEqual([x["id"] for x in b],
                         ["c00-001", "c01-000", "c01-001", "c01-002", "c01-003", "c02-000", "c02-001"])
        self.assertEqual([x["tipo"] for x in b],
                         ["titulo", "capitulo", "parrafo", "imagen", "parrafo", "capitulo", "parrafo"])
        self.assertEqual(b[2]["texto"], "Papá no lloraba.")
        self.assertEqual(b[3]["src"], "ilustracion-1.png")
        self.assertEqual(b[4]["texto"], "—¿Dónde está?")


if __name__ == "__main__":
    unittest.main()
