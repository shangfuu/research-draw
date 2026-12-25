import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/research-draw/scripts'
sys.path.insert(0, str(SCRIPTS))
from figlib import Figure
from check_labels import check, check_terms, unique


class PaperLabelTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.stem = str(self.root / 'overview')
        self.paper = self.root / 'source.tex'
        self.paper.write_text(r'Example Gated Mixing Attention (EGMA) $L_{\text{pred}}$')
        self.spec = {
            'terms': {
                'name': dict(text='Example Gated Mixing Attention', source='source.tex'),
                'short': dict(text='EGMA', source='source.tex'),
                'pred': dict(text='L_{pred}', tex=r'L_{\text{pred}}', source='source.tex')
            },
            'figures': {'overview': {'title': '[[short]] ([[name]])', 'map': '[[pred]]'}}
        }

    def draw(self, name='Example Gated\nMixing Attention', symbol='*L*_{pred}'):
        fig = Figure(1200, 300)
        fig.text('title', 10, 20, 650, 180, '**EGMA** ('+name+')', 28)
        fig.text('map', 720, 20, 400, 180, symbol, 28, rot=True)
        fig.save(self.stem)

    def run_check(self):
        return check(self.stem, self.spec, self.root)

    def test_wrap_and_style_pass_but_stale_paper_fails(self):
        self.draw()
        self.assertEqual(self.run_check(), [])
        self.paper.write_text('EGMA')
        self.assertEqual(len([s for s in self.run_check() if s.startswith('SOURCE')]), 2)

    def test_wrong_expansion_and_notation(self):
        for wrong in ['L', 'l_{pred}', 'L^{pred}', 'L̂_{pred}', 'L_{Pred}']:
            with self.subTest(wrong=wrong):
                self.draw('Example Mixed Gating Attention', wrong)
                self.assertEqual([s.split(':')[0] for s in self.run_check()], ['LABEL map', 'LABEL title'])

    def test_export_only_change(self):
        self.draw()
        svg = Path(self.stem+'.svg')
        svg.write_text(svg.read_text().replace('>pred<', '>ref<'))
        self.assertTrue(any('EXPORT SVG' in s and 'L_{ref}' in s for s in self.run_check()))

    def test_reflow_needs_review_and_cannot_drop_nodes(self):
        self.draw()
        labels = self.spec['figures']['overview']
        labels['old'] = labels.pop('map')
        self.assertEqual([s.split(':')[0] for s in self.run_check()], ['UNREVIEWED map', 'LABEL old'])

    def test_swapped_svg_nodes_with_same_word_inventory(self):
        self.draw()
        svg = Path(self.stem+'.svg')
        xml = svg.read_text().replace('data-node="title"', 'data-node="temp"')
        xml = xml.replace('data-node="map"', 'data-node="title"')
        svg.write_text(xml.replace('data-node="temp"', 'data-node="map"'))
        self.assertEqual(len(self.run_check()), 2)

    def test_paper_name_as_plain_text_fails(self):
        self.draw('Example Mixed Gating Attention')
        labels = self.spec['figures']['overview']
        labels['title'] = 'EGMA (Example Mixed Gating Attention)'
        self.assertEqual([s.split(':')[0] for s in self.run_check()], ['LITERAL title'])

    def test_unregistered_acronym_from_paper_fails_but_prose_passes(self):
        del self.spec['terms']['short']
        self.spec['figures']['overview']['title'] = 'EGMA ([[name]])'
        self.draw()
        self.assertEqual([s.split(':')[0] for s in self.run_check()], ['LITERAL title'])
        self.paper.write_text(self.paper.read_text().replace('EGMA', 'the module'))
        self.assertEqual(self.run_check(), [])

    def test_vocabulary_alone_before_drawing(self):
        self.assertEqual(check_terms(self.spec['terms'], self.root)[0], [])
        self.spec['terms']['name']['text'] = 'Example Mixed Gating Attention'
        self.assertEqual([s.split(':')[0] for s in check_terms(self.spec['terms'], self.root)[0]], ['SOURCE name'])

    def test_duplicate_bindings_fail(self):
        with self.assertRaises(ValueError):
            json.loads('{"id": 1, "id": 2}', object_pairs_hook=unique)
