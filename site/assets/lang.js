// Shows English or Bengali text: ?lang=bn / ?lang=en, else the last choice, else the browser language.
(function(){
  var q=new URLSearchParams(location.search).get('lang');
  var lang=q||localStorage.getItem('ovz-lang')||((navigator.language||'').indexOf('bn')===0?'bn':'en');
  function set(l){
    lang=l;localStorage.setItem('ovz-lang',l);
    document.documentElement.lang=l;
    document.querySelectorAll('.en').forEach(function(e){e.hidden=l!=='en'});
    document.querySelectorAll('.bn').forEach(function(e){e.hidden=l!=='bn'});
    document.querySelectorAll('.lang button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.l===l)});
  }
  document.addEventListener('DOMContentLoaded',function(){
    document.querySelectorAll('.lang button').forEach(function(b){b.onclick=function(){set(b.dataset.l)}});
    set(lang);
  });
})();
