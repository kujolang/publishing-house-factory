// Invoke the installed CMS reader only on disposable copies of public example runs.
import {execFileSync} from 'node:child_process';
import {cpSync,mkdtempSync,rmSync,appendFileSync,mkdirSync,readFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {resolve,join} from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const [cms,legacy,authored]=process.argv.slice(2);
const {createFactoryReader}=await import(pathToFileURL(resolve(cms,'ecosystem/packages/publishing-house/src/factory.mjs')));
const base=mkdtempSync(join(tmpdir(),'factory-cms-'));
try{
 const factoryRoot=join(base,'factory');
 execFileSync('git',['clone','--local','--quiet','.',factoryRoot]);
 const factoryCommit=execFileSync('git',['rev-parse','HEAD'],{encoding:'utf8'}).trim();
 const reader=createFactoryReader({factoryRoot,factoryCommit});
 for(const run of [legacy,authored]){
  assert.match(run,/^[a-z0-9-]+$/);
  const dir=join(factoryRoot,'.runtime/runs',run);
  mkdirSync(dir,{recursive:true});
  for(const part of ['input','output','items','phases','proposals','requests','summary.json']){
   try{cpSync(join('.runtime/runs',run,part),join(dir,part),{recursive:true})}
   catch(e){if(!['requests','proposals'].includes(part)||e.code!=='ENOENT')throw e}
  }
  const {packageSha256:sha256}=JSON.parse(readFileSync(join(dir,'summary.json')));
  if(run===legacy){
   const candidate=await reader({run,sha256});
   assert.equal(candidate.provenance.factory_commit,factoryCommit);
   appendFileSync(join(dir,'output/article.md'),'changed');
   await assert.rejects(reader({run,sha256}),{status:409});
  }else await assert.rejects(reader({run,sha256}),/local human review candidate/);
 }
 console.log(JSON.stringify({factoryCommit,legacy,authored,changedBytes:'rejected',v2:'refused',published:false}));
}finally{rmSync(base,{recursive:true,force:true})}
