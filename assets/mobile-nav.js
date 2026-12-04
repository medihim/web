(function(){
  'use strict';
  var LANG=(document.documentElement.getAttribute('lang')||'ko').toLowerCase();
  var I18N={
    ko:{contactHead:'문의',ig1:'메디힘 Instagram ↗',ig1l:'메디힘 인스타그램 새 창에서 열기',ig2:'이뻐 Japan Instagram ↗',ig2l:'이뻐 일본 공식 인스타그램 새 창에서 열기',infoLabel:'메디힘 사업자 정보',bizNo:'사업자번호',regNo:'외국인환자 유치사업자 등록번호',regVal:'A-2026-01-06978호',addr:'주소',addrVal:'서울 서초구 잠원동 25-13 리더스빌딩 2F',rights:'본 사이트의 모든 콘텐츠(텍스트, 이미지, 디자인, UI 등)의 저작권은 ㈜메디힘에 있으며, 사전 서면 동의 없이 전재, 전송, 복제, 배포, 스크래핑, 변형 및 상업적 이용을 금합니다.',open:'전체 메뉴 열기',close:'전체 메뉴 닫기',closeShort:'메뉴 닫기',panel:'모바일 전체 메뉴',cta:'메디힘에 문의하기'},
    en:{contactHead:'Contact',ig1:'Medihim Instagram ↗',ig1l:'Open Medihim Instagram in a new window',ig2:'IPPEO Japan Instagram ↗',ig2l:'Open IPPEO Japan Instagram in a new window',infoLabel:'Medihim company information',bizNo:'Business Registration No.',regNo:'Foreign Patient Attraction Business Registration No.',regVal:'A-2026-01-06978',addr:'Address',addrVal:'2F Leaders Building, 25-13 Jamwon-dong, Seocho-gu, Seoul, Korea',rights:'All content on this site (text, images, design, UI, etc.) is copyrighted by Medihim Inc. Reproduction, transmission, copying, distribution, scraping, modification or commercial use without prior written consent is prohibited.',open:'Open menu',close:'Close menu',closeShort:'Close menu',panel:'Mobile menu',cta:'Contact Medihim'},
    ja:{contactHead:'お問い合わせ',ig1:'メディヒム Instagram ↗',ig1l:'メディヒムのInstagramを新しいウィンドウで開く',ig2:'イッポ Japan Instagram ↗',ig2l:'イッポ日本公式Instagramを新しいウィンドウで開く',infoLabel:'メディヒム 会社情報',bizNo:'事業者登録番号',regNo:'外国人患者誘致事業者登録番号',regVal:'A-2026-01-06978',addr:'所在地',addrVal:'韓国ソウル特別市瑞草区蚕院洞25-13 リーダースビル2F',rights:'本サイトのすべてのコンテンツ（テキスト、画像、デザイン、UIなど）の著作権は株式会社メディヒムに帰属します。事前の書面による同意なく、転載、送信、複製、配布、スクレイピング、改変および商業的利用を行うことを禁じます。',open:'メニューを開く',close:'メニューを閉じる',closeShort:'メニューを閉じる',panel:'モバイルメニュー',cta:'メディヒムに問い合わせる'},
    'zh-hans':{contactHead:'联系我们',ig1:'Medihim Instagram ↗',ig1l:'在新窗口打开 Medihim Instagram',ig2:'IPPEO Japan Instagram ↗',ig2l:'在新窗口打开 IPPEO 日本官方 Instagram',infoLabel:'Medihim 公司信息',bizNo:'企业登记号',regNo:'外国人患者招揽事业者登记号',regVal:'A-2026-01-06978',addr:'地址',addrVal:'韩国首尔特别市瑞草区蚕院洞25-13 Leaders大厦2F',rights:'本网站所有内容（文字、图片、设计、UI等）的著作权均归Medihim株式会社所有。未经事先书面同意，禁止转载、传输、复制、发布、爬取、修改及商业使用。',open:'打开菜单',close:'关闭菜单',closeShort:'关闭菜单',panel:'移动端菜单',cta:'联系 Medihim'},
    'zh-hant-tw':{contactHead:'聯絡我們',ig1:'Medihim Instagram ↗',ig1l:'在新視窗開啟 Medihim Instagram',ig2:'IPPEO Japan Instagram ↗',ig2l:'在新視窗開啟 IPPEO 日本官方 Instagram',infoLabel:'Medihim 公司資訊',bizNo:'事業登記號碼',regNo:'外國人患者招攬業者登記號碼',regVal:'A-2026-01-06978',addr:'地址',addrVal:'韓國首爾特別市瑞草區蠶院洞25-13 Leaders大樓2F',rights:'本網站所有內容（文字、圖片、設計、UI等）之著作權均屬於Medihim股份有限公司。未經事前書面同意，禁止轉載、傳輸、複製、散布、爬取、改作及商業利用。',open:'開啟選單',close:'關閉選單',closeShort:'關閉選單',panel:'行動版選單',cta:'聯絡 Medihim'}
  };
  var T=I18N[LANG]||I18N.ko;
  function ensureInstagramFooterLinks(){
    var footer=document.querySelector('footer .foot');
    if(!footer)return;
    var columns=footer.children;
    var target=null;
    for(var i=0;i<columns.length;i++){
      var heading=columns[i].querySelector&&columns[i].querySelector('h4');
      if(heading&&heading.textContent.trim()===T.contactHead){target=columns[i];break}
    }
    if(!target&&columns.length)target=columns[columns.length-1];
    if(!target)return;
    var channels=[
      {href:'https://www.instagram.com/medihim.kr/',text:T.ig1,label:T.ig1l},
      {href:'https://www.instagram.com/ippeo_jp/',text:T.ig2,label:T.ig2l}
    ];
    for(var j=0;j<channels.length;j++){
      var channel=channels[j];
      if(target.querySelector('a[href="'+channel.href+'"]'))continue;
      var link=document.createElement('a');
      link.href=channel.href;
      link.target='_blank';
      link.rel='noopener noreferrer';
      link.className='footer-instagram-link';
      link.setAttribute('aria-label',channel.label);
      link.textContent=channel.text;
      target.appendChild(link);
    }
  }
  function ensureFooterLegal(){
    var footer=document.querySelector('footer');
    if(!footer){
      footer=document.createElement('footer');
      footer.className='mh-legal-only';
      document.body.appendChild(footer);
    }
    if(footer.querySelector('.footer-legal'))return;
    var legal=document.createElement('div');
    legal.className='wrap footer-legal';
    legal.innerHTML='<address class="footer-company-info" aria-label="'+T.infoLabel+'">'+
      '<span><b>'+T.bizNo+'</b> 512-86-03805</span>'+
      '<span><b>'+T.regNo+'</b> '+T.regVal+'</span>'+
      '<span><b>'+T.addr+'</b> '+T.addrVal+'</span>'+
      '</address>'+
      '<p class="footer-content-rights">'+T.rights+'</p>'+
      '<p class="footer-copyright">Copyright © 2026 medihim Inc. All Rights Reserved.</p>';
    footer.appendChild(legal);
  }
  document.addEventListener('click',function(event){var open=document.querySelectorAll('details.lang-menu[open]');for(var i=0;i<open.length;i++){if(!open[i].contains(event.target))open[i].removeAttribute('open')}});
  ensureInstagramFooterLinks();
  ensureFooterLegal();
  if(document.querySelector('.mh-menu-toggle'))return;
  var nav=document.querySelector('header .nav');
  var source=nav&&nav.querySelector('.gnb');
  if(!nav||!source)return;
  var toggle=document.createElement('button');
  toggle.className='mh-menu-toggle';toggle.type='button';toggle.setAttribute('aria-label',T.open);toggle.setAttribute('aria-expanded','false');toggle.setAttribute('aria-controls','mh-mobile-menu');
  toggle.innerHTML='<span></span><span></span><span></span>';
  nav.appendChild(toggle);
  var menu=document.createElement('div');
  menu.className='mh-mobile-menu';menu.id='mh-mobile-menu';menu.setAttribute('aria-hidden','true');
  menu.innerHTML='<button class="mh-mobile-backdrop" type="button" aria-label="'+T.closeShort+'"></button><aside class="mh-mobile-panel" aria-label="'+T.panel+'"><div class="mh-mobile-head"><b>MEDIHIM MENU</b><button class="mh-mobile-close" type="button" aria-label="'+T.closeShort+'">×</button></div><nav class="mh-mobile-nav">'+source.innerHTML+'</nav><a class="mh-mobile-cta" href="contact.html">'+T.cta+' <span>↗</span></a><div class="mh-mobile-foot">MEDICAL ECOSYSTEM ORCHESTRATOR</div></aside>';
  document.body.appendChild(menu);
  var panel=menu.querySelector('.mh-mobile-panel');
  var closeBtn=menu.querySelector('.mh-mobile-close');
  var backdrop=menu.querySelector('.mh-mobile-backdrop');
  var lastFocus=null;
  function openMenu(){lastFocus=document.activeElement;menu.setAttribute('aria-hidden','false');toggle.setAttribute('aria-expanded','true');toggle.setAttribute('aria-label',T.close);document.body.classList.add('mh-menu-open');requestAnimationFrame(function(){menu.classList.add('is-open');closeBtn.focus()})}
  function closeMenu(returnFocus){menu.classList.remove('is-open');toggle.setAttribute('aria-expanded','false');toggle.setAttribute('aria-label',T.open);document.body.classList.remove('mh-menu-open');setTimeout(function(){menu.setAttribute('aria-hidden','true')},340);if(returnFocus!==false)(lastFocus||toggle).focus()}
  toggle.addEventListener('click',function(){if(menu.classList.contains('is-open'))closeMenu();else openMenu()});
  closeBtn.addEventListener('click',function(){closeMenu()});backdrop.addEventListener('click',function(){closeMenu()});
  menu.querySelectorAll('a').forEach(function(link){link.addEventListener('click',function(){closeMenu(false)})});
  document.addEventListener('keydown',function(event){if(!menu.classList.contains('is-open'))return;if(event.key==='Escape'){event.preventDefault();closeMenu();return}if(event.key==='Tab'){var items=Array.prototype.slice.call(panel.querySelectorAll('a,button')).filter(function(el){return !el.disabled&&el.offsetParent!==null});if(!items.length)return;var first=items[0],last=items[items.length-1];if(event.shiftKey&&document.activeElement===first){event.preventDefault();last.focus()}else if(!event.shiftKey&&document.activeElement===last){event.preventDefault();first.focus()}}});
  window.addEventListener('resize',function(){if(window.innerWidth>900&&menu.classList.contains('is-open'))closeMenu(false)},{passive:true});
})();
