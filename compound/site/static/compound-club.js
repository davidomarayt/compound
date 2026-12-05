(function(){'use strict';
document.querySelectorAll('[data-club-native]').forEach(function(form){
 if(form.dataset.bound)return;form.dataset.bound='1';
 const status=form.querySelector('.club-status'),button=form.querySelector('button'),fallback=form.parentElement.querySelector('[data-club-fallback]');
 function show(message){status.hidden=false;status.textContent=message;}
 fallback.addEventListener('toggle',function(){if(!fallback.open||fallback.dataset.loaded)return;fallback.dataset.loaded='1';const s=document.createElement('script');s.async=true;s.src='https://subscribe-forms.beehiiv.com/v3/loader.js';s.setAttribute('data-beehiiv-form','e8b24e2b-3340-4961-b648-19642c89c157');fallback.querySelector('[data-club-embed]').appendChild(s);});
 form.addEventListener('submit',async function(e){e.preventDefault();if(button.disabled||!form.reportValidity())return;button.disabled=true;show('Joining…');try{
 const response=await fetch(form.action,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:form.elements.email.value.trim(),consent:form.elements.consent.checked,website:form.elements.website.value}),signal:AbortSignal.timeout(15000)});
 const result=await response.json();if(!response.ok||!result.ok)throw new Error('Signup failed');form.reset();show('Thank you! Check your inbox to confirm your subscription.');
 }catch{show('Unable to sign up right now. Please try again or use the alternative signup below.');fallback.open=true;}finally{button.disabled=false;}
 });
});
})();