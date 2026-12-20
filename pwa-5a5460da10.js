/* PWA shell only: explicit activation after durable history save; no analytics or data deletion. */
(function(){'use strict';
const $=id=>document.getElementById(id);
let promptEvent=null,registration=null,checking=false,updating=false;
const checkButton=$('checkAppUpdates'),updateButton=$('updateAppNow'),dialog=$('pwaUpdateDialog');
$('pwaBanner').hidden=false;
function installed(){return matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;}
function installLabel(){$('installApp').hidden=installed()||!promptEvent;}
window.addEventListener('beforeinstallprompt',event=>{event.preventDefault();promptEvent=event;installLabel();});
window.addEventListener('appinstalled',()=>{promptEvent=null;installLabel();});
$('installApp').addEventListener('click',async()=>{if(!promptEvent)return;const p=promptEvent;promptEvent=null;await p.prompt();await p.userChoice;installLabel();});
function note(text){$('pwaUpdateStatus').textContent=text;}
function controls(){checkButton.disabled=!registration||checking||updating;updateButton.disabled=!registration?.waiting||checking||updating;}
function updateNote(){
 if(updating)return;
 if(registration?.waiting)note('An update is ready. Tap Update Now to save history and reload. Close other Voca Flyers windows first.');
 else if(registration?.installing)note('Downloading update files. Keep this page open; your history is unchanged.');
 else if(!checking)note('No update waiting. Tap Check for Updates while online.');
 controls();
}
function watch(worker){if(!worker)return;worker.addEventListener('statechange',()=>{updateNote();setTimeout(updateNote,100);if(worker.state==='activated')readyStatus();if(worker.state==='redundant'&&!registration?.active)$('pwaStatus').textContent='Offline installation failed. Check the network and host file paths, then reload.';});}
function readyStatus(){const controller=navigator.serviceWorker.controller;if(!controller){$('pwaStatus').textContent='Preparing offline app files. Pictures and speech are separate.';return;}const channel=new MessageChannel();channel.port1.onmessage=e=>{const d=e.data;if(d?.type==='OFFLINE_STATUS'){$('pwaStatus').textContent=d.ready?(navigator.onLine?'App and vocabulary ready offline. Save pictures separately.':'Offline: app and vocabulary ready; only saved pictures and device voices may work.'):'Offline files are incomplete. Reconnect and reload before relying on offline use.';$('pwaVersion').textContent='Offline build: '+d.version;channel.port1.close();}};controller.postMessage({type:'CHECK_OFFLINE'},[channel.port2]);}
async function checkUpdates(){
 if(!registration||checking||updating)return;
 if(!navigator.onLine){note('You are offline. Connect to the Internet and check again.');return;}
 checking=true;controls();note('Checking for updates…');
 try{await registration.update();if(registration.waiting)note('An update is ready. Tap Update Now to save history and reload.');else if(registration.installing)note('Downloading update files. Keep this page open.');else note('You are up to date.');}
 catch(e){note('Unable to check for updates. Check the Internet connection and try again.');}
 finally{checking=false;controls();}
}
dialog.addEventListener('cancel',e=>{if(updating)e.preventDefault();});
async function activateUpdate(){
 const worker=registration?.waiting;
 if(!worker||updating||checking)return;
 if(typeof dialog.showModal!=='function'){note('This browser cannot safely apply an update in place. Save & pause, close all app windows and reopen.');return;}
 updating=true;controls();$('pwaUpdateProgress').textContent='Saving on-device history and preferences…';dialog.showModal();
 try{
  await window.FlyersPrepareUpdate();
  if(worker!==registration.waiting)throw Error('The waiting update changed. Check for updates again.');
  $('pwaUpdateProgress').textContent='History saved. Activating the verified offline update…';
  await new Promise((resolve,reject)=>{
   const channel=new MessageChannel(),previous=navigator.serviceWorker.controller;
   let accepted=false,changed=false;
   const finish=(error)=>{clearTimeout(timer);channel.port1.close();navigator.serviceWorker.removeEventListener('controllerchange',onChange);error?reject(error):resolve();};
   const onChange=()=>{changed=navigator.serviceWorker.controller!==previous;if(accepted&&changed)finish();};
   const timer=setTimeout(()=>finish(Error('The update did not finish in time. Your history is saved. Close all Voca Flyers windows and reopen, or try again.')),45000);
   navigator.serviceWorker.addEventListener('controllerchange',onChange);
   channel.port1.onmessage=e=>{const d=e.data;if(d?.type==='UPDATE_BLOCKED')finish(Error(d.reason));else if(d?.type==='UPDATE_ACCEPTED'){accepted=true;onChange();}};
   try{worker.postMessage({type:'ACTIVATE_SAVED_UPDATE'},[channel.port2]);}catch(e){finish(e);}
  });
  $('pwaUpdateProgress').textContent='Update installed. Reopening…';location.reload();
 }catch(e){window.FlyersReleaseUpdate?.();updating=false;dialog.close();note(e.message||'Update stopped safely. Please retry.');controls();}
}
checkButton.addEventListener('click',checkUpdates);updateButton.addEventListener('click',activateUpdate);
if(!window.isSecureContext||!['https:','http:'].includes(location.protocol)||!('serviceWorker'in navigator)){note('App updates require an HTTPS website with service worker support.');$('pwaStatus').textContent='Open this PWA from HTTPS (or localhost for computer testing). A local HTML file cannot install the offline app.';return;}
navigator.serviceWorker.register('./sw.js',{scope:'./',updateViaCache:'none'}).then(reg=>{registration=reg;updateNote();watch(reg.installing);reg.addEventListener('updatefound',()=>{watch(reg.installing);updateNote();});readyStatus();}).catch(e=>{note('Offline registration failed. Reload online before checking for updates.');$('pwaStatus').textContent='Offline setup failed: '+e.message;});
navigator.serviceWorker.addEventListener('controllerchange',readyStatus);window.addEventListener('online',()=>{readyStatus();registration?.update().catch(()=>{});});window.addEventListener('offline',()=>refreshOffline());
function refreshOffline(){readyStatus();if(!updating&&!checking&&!registration?.waiting)note('Offline. Connect to the Internet to check for updates.');}
installLabel();
})();
