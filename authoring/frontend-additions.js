// Integrated demo controls. All values shown come from the running application.
function demoControls(health) {
  let controls=$('demo-controls');
  if (!controls) {controls=node('section');controls.id='demo-controls';document.querySelector('header').after(controls);}
  if (features.language_ui && !$('reply-language')) {
    const label=node('label','Reply language '),select=node('select');select.id='reply-language';
    for (const name of ['English','Mandarin']) {const option=node('option',name);option.value=name;select.append(option);}
    label.append(select);controls.append(label);
  }
  if (features.managed_session_ui && !$('managed-id')) {const label=node('p','Fresh session · send a message to create its managed ID');label.id='managed-id';controls.append(label);}
  if (features.style_presets && !$('style-presets')) {
    const group=node('div');group.id='style-presets';
    for (const [label,instructions] of [['Concise','Answer in at most three short bullets.'],['Step-by-step','Answer with numbered next steps.']]) {
      const button=node('button',label);
      button.onclick=()=>{$('instructions').value=instructions;$('config-status').textContent='Click Save, then start a new conversation.';};
      group.append(button);
    }
    $('builder').prepend(group);
  }
  if (features.readiness_ui && !$('readiness')) {
    const box=node('section');box.id='readiness';const button=node('button','Refresh readiness'),output=node('pre');
    button.onclick=async()=>{
      try {const data=await api('/api/readiness');
        const describe=(r)=>r.status==='Not run'?'Not run':(r.tests ? (r.tests.every(t=>t.result==='pass')?'pass':'fail') : r.status)+' · '+new Date(r.timestamp*1000).toLocaleString();
        output.textContent='API key: '+(data.key_configured?'Configured (not validated)':'Missing — run make configure')+'\nDoctor: '+describe(data.doctor)+'\nRegression: '+describe(data.regression)+'\nRun make doctor and make regression to update these results.';
      }catch(error){output.textContent=error.message;}
    };
    box.append(node('h3','Local readiness'),button,output);controls.append(box);button.click();
  }
}
