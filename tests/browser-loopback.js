const field=document.querySelector('#q');
const picker=document.querySelector('#engine');
for(const option of picker.options) {
 picker.value=option.value;
 picker.dispatchEvent(new Event('change'));
 if(new URL(destination('A & B',picker.value)).searchParams.get('q')!=='A & B') throw Error();
}
field.value='Mallow OS + test';
picker.value='DuckDuckGo';
if(destination(field.value,picker.value)==='https://duckduckgo.com/?q=Mallow+OS+%2B+test'){
 engines.set('DuckDuckGo','http://127.0.0.1:8888/cgi-bin/check');
 document.querySelector('form').requestSubmit();
}
