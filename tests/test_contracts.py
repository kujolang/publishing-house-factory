import json
from pathlib import Path
import sys
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from common import confined,digest,write,verify_package
from editorial import validate_claims,validate_document,validate_schema,DOCUMENT,preview
import factory
from factory import run_phases, validate_brief

class Contracts(unittest.TestCase):
    def test_example_brief(self):
        brief,sources=validate_brief(Path(__file__).resolve().parents[1]/'examples/videoops-launch.json')
        self.assertEqual(len(sources),2)
        self.assertIn('constraints',brief)

    def test_tick_pacing_waits_only_for_the_next_receipt_second(self):
        with tempfile.TemporaryDirectory() as directory:
            run=Path(directory)
            item=run/'items/campaign.json'
            write(item,{'status':'ready','phase_index':0})
            operator=Mock()
            def tick(*_):
                phase=operator.tick.call_count
                write(item,{'status':'blocked' if phase==2 else 'in_progress','phase_index':phase})
                return {'created_at':f'1970-01-01T00:00:0{phase}Z'}
            operator.tick.side_effect=tick
            with patch('factory.time.time',side_effect=[1.75,2.01,3.05]), patch('factory.time.sleep') as sleep:
                self.assertEqual(run_phases(run,operator)['status'],'blocked')
            sleep.assert_called_once_with(0.25)
            self.assertEqual(operator.tick.call_count,2)

    def test_dependency_identity_and_status_reject_wrong_nested_or_dirty_checkouts(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            deps=root/'deps'
            checkout=deps/'canonical'
            checkout.mkdir(parents=True)

            def git(*args):
                return subprocess.check_output(['git','-C',str(checkout),*args],text=True,stderr=subprocess.DEVNULL).strip()

            git('init','-q')
            git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid',
                '-c','commit.gpgsign=false','commit','--allow-empty','-qm','fixture')
            commit=git('rev-parse','HEAD')
            nested=checkout/'nested'
            nested.mkdir()
            lock={'repositories':{'canonical':{'commit':commit},'canonical/nested':{'commit':commit}}}
            write(root/'sources.lock.json',lock)
            with patch.object(factory,'ROOT',root), patch.object(factory,'DEPS',deps):
                self.assertEqual([row['ok'] for row in factory.dependency_checks()],[True,False])
                lock['repositories']['canonical']['commit']='0'*40
                write(root/'sources.lock.json',lock)
                self.assertFalse(factory.dependency_checks()[0]['ok'])
                lock['repositories']['canonical']['commit']=commit
                write(root/'sources.lock.json',lock)
                write(checkout/'untracked.txt','dirty')
                self.assertFalse(factory.dependency_checks()[0]['ok'])

    def test_structured_write_preserves_format_and_discards_partial_encoding(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'record.json'
            value={'text':['江 café \n' * 8000, {'a': True, 'b': None, 'c': 123}]}
            expected=(json.dumps(value,indent=2,ensure_ascii=False)+'\n').encode('utf-8')
            write(path,value)
            self.assertEqual(path.read_bytes(),expected)
            with self.assertRaises(TypeError):
                write(path,[value,object()])
            self.assertEqual(path.read_bytes(),expected)
            self.assertEqual(list(path.parent.iterdir()),[path])

    def test_path_escape(self):
        with tempfile.TemporaryDirectory() as d:
            for p in ['../secret','/etc/passwd','a/../../b']:
                with self.assertRaises(ValueError):confined(d,p)
            Path(d,'link').symlink_to('/tmp')
            with self.assertRaises(ValueError):confined(d,'link/anything')

    def test_exact_support(self):
        sources={'source':{'text':'Observed setup was five minutes.'}}
        claim={'id':'setup','text':'Setup was five minutes.','sourceId':'source','quote':'Observed setup was five minutes.','qualification':'one observation'}
        validate_claims([claim],sources)
        for field,value in [('quote','Setup takes three minutes everywhere.'),('sourceId','missing'),('id','../../escape')]:
            changed={**claim,field:value}
            with self.assertRaises(ValueError):validate_claims([changed],sources)
        with self.assertRaises(ValueError):validate_claims([claim,claim],sources)

    def test_document_citations(self):
        doc={'title':'Hello','blocks':[{'text':'A fact','claimIds':['known']}]}
        validate_document(doc,[{'id':'known'}])
        with self.assertRaises(ValueError):validate_document(doc,[{'id':'different'}])
        with self.assertRaises(ValueError):validate_schema({**doc,'command':'rm -rf /'},DOCUMENT)

    def test_html_escaping(self):
        page=preview({'title':'<script>alert(1)</script>','blocks':[{'text':'<img src=x onerror=alert(1)>','claimIds':[]}]})
        self.assertNotIn('<script>',page)
        self.assertNotIn('<img',page)
        self.assertIn('&lt;script&gt;',page)

    def test_package_drift(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);p=write(root/'output/article.md','original')
            write(root/'output/package.json',{'schema':'kujo.publishing-house-factory.package/v1','files':[{'path':'output/article.md','sha256':digest(p)}]})
            self.assertEqual(len(verify_package(root)),64)
            extra=write(root/'output/unlisted.md','Unlisted addition')
            with self.assertRaisesRegex(ValueError,'unexpected retained files'):
                verify_package(root)
            extra.unlink()
            manifest=root/'output/package.json'
            original={'path':'output/article.md','sha256':digest(p),'bytes':p.stat().st_size}
            for entries in [[original,original],[{**original,'bytes':0}]]:
                write(manifest,{'schema':'kujo.publishing-house-factory.package/v1','files':entries})
                with self.assertRaisesRegex(ValueError,'Package drift'):
                    verify_package(root)
            write(manifest,{'schema':'kujo.publishing-house-factory.package/v1','files':[original]})
            p.write_text('changed')
            with self.assertRaisesRegex(ValueError,'drift'):verify_package(root)

    def test_unlisted_package_artifact_is_rejected_without_hashing_it(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            article=write(root/'output/article.md','reviewed')
            write(root/'output/package.json',{'schema':'kujo.publishing-house-factory.package/v1',
                  'files':[{'path':'output/article.md','sha256':digest(article)}]})
            extra=write(root/'input/unlisted.bin',b'not retained in the manifest')
            with patch('common.fingerprint',side_effect=AssertionError('unexpected artifact read')):
                with self.assertRaisesRegex(ValueError,'unexpected retained files'):
                    verify_package(root)
            extra.unlink()
            self.assertEqual(len(verify_package(root)),64)

    def test_missing_source_and_bad_url(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);source=write(root/'source.txt','A preserved source.')
            base={'schema':'kujo.publishing-house-factory.brief/v1','title':'Example','audience':'Readers','objective':'Explain','voice':'Direct','constraints':[],'sources':[{'id':'a','path':'source.txt','url':'https://example.com/source'}]}
            p=write(root/'brief.json',base)
            source.write_bytes(b'A preserved source.\r\nExact Windows line endings.\r\n')
            _, packet=validate_brief(p)
            self.assertIn('\r\n',packet[0]['text'])
            self.assertEqual(packet[0]['sha256'],digest(source))
            base['sources'][0]['url']='javascript:alert(1)';write(p,base)
            with self.assertRaises(ValueError):validate_brief(p)
            base['sources'][0]['url']='https://example.com';source.unlink();write(p,base)
            with self.assertRaises(ValueError):validate_brief(p)

if __name__=='__main__':unittest.main()
