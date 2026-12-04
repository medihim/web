(function(){
  'use strict';
  var LANG=(document.documentElement.getAttribute('lang')||'ko').toLowerCase();
  var mapsKo={
    company:{label:'MEDICAL ECOSYSTEM',nodes:['의료진','환자','글로벌 시장','기술·서비스'],result:'지속 가능한 의료 생태계'},
    business:{label:'GROWTH SYSTEM',nodes:['시장 진단','마케팅','상담·예약','CRM·운영'],result:'반복 가능한 성장'},
    platform:{label:'PATIENT JOURNEY',nodes:['탐색','상담','예약·방문','귀국 후 연결'],result:'안심할 수 있는 결정'},
    projects:{label:'EXECUTION LOOP',nodes:['문제 진단','구조 설계','현장 실행','데이터 개선'],result:'검증 가능한 성과'},
    insights:{label:'KNOWLEDGE FLOW',nodes:['시장 데이터','환자 행동','운영 경험','관점·해석'],result:'다음 의사결정'},
    careers:{label:'PEOPLE SYSTEM',nodes:['전문성','협업','실험','책임'],result:'함께 만드는 기준'}
  };
  var NODES={
    en:{company:[['Doctors','Patients','Global markets','Tech & services'],'A sustainable healthcare ecosystem'],business:[['Market diagnosis','Marketing','Consultation & booking','CRM & operations'],'Repeatable growth'],platform:[['Discover','Consult','Book & visit','Connect after returning home'],'Decisions patients can trust'],projects:[['Diagnose problems','Design structure','Execute on site','Improve with data'],'Verifiable results'],insights:[['Market data','Patient behavior','Operating experience','Perspective & interpretation'],'The next decision'],careers:[['Expertise','Collaboration','Experimentation','Ownership'],'Standards we build together']},
    ja:{company:[['医師','患者様','グローバル市場','技術・サービス'],'持続可能な医療エコシステム'],business:[['市場診断','マーケティング','相談・予約','CRM・運営'],'再現可能な成長'],platform:[['探索','相談','予約・来院','帰国後のつながり'],'安心できる決定'],projects:[['課題の診断','構造の設計','現場での実行','データによる改善'],'検証可能な成果'],insights:[['市場データ','患者行動','運営の経験','視点・解釈'],'次の意思決定'],careers:[['専門性','協働','実験','責任'],'ともにつくる基準']},
    'zh-hans':{company:[['医生','患者','全球市场','技术与服务'],'可持续的医疗生态系统'],business:[['市场诊断','营销','咨询与预约','CRM与运营'],'可复制的成长'],platform:[['探索','咨询','预约与到院','回国后衔接'],'安心的决定'],projects:[['诊断问题','设计结构','现场执行','数据改进'],'可验证的成效'],insights:[['市场数据','患者行为','运营经验','观点与解读'],'下一个决策'],careers:[['专业','协作','实验','责任'],'共同打造的标准']},
    'zh-hant-tw':{company:[['醫師','患者','全球市場','技術與服務'],'永續的醫療生態系'],business:[['市場診斷','行銷','諮詢與預約','CRM 與營運'],'可複製的成長'],platform:[['探索','諮詢','預約與到院','回國後銜接'],'安心的決定'],projects:[['診斷問題','設計結構','現場執行','數據改善'],'可驗證的成效'],insights:[['市場數據','患者行為','營運經驗','觀點與解讀'],'下一個決策'],careers:[['專業','協作','實驗','責任'],'共同打造的標準']}
  };
  var maps=mapsKo;
  if(NODES[LANG]){maps={};Object.keys(mapsKo).forEach(function(k){var t=NODES[LANG][k];maps[k]=t?{label:mapsKo[k].label,nodes:t[0],result:t[1]}:mapsKo[k];});}
  var ARIA={ko:function(d){return d.nodes.join(', ')+'을 연결해 '+d.result+'을 만드는 메디힘의 구조';},en:function(d){return 'How Medihim connects '+d.nodes.join(', ')+' to create '+d.result.toLowerCase();},ja:function(d){return d.nodes.join('、')+'をつなぎ、'+d.result+'をつくるメディヒムの仕組み';},'zh-hans':function(d){return 'Medihim 连接'+d.nodes.join('、')+'，创造'+d.result+'的结构';},'zh-hant-tw':function(d){return 'Medihim 串連'+d.nodes.join('、')+'，創造'+d.result+'的架構';}};
  var aria=ARIA[LANG]||ARIA.ko;
  document.querySelectorAll('.menu-kv').forEach(function(section){
    var data=maps[section.dataset.menu],stage=section.querySelector('.menu-kv-stage');
    if(!data||!stage||stage.querySelector('.menu-system-map'))return;
    var map=document.createElement('div');map.className='menu-system-map';map.setAttribute('aria-label',aria(data));
    map.innerHTML='<div class="menu-system-label">'+data.label+'</div><div class="menu-system-photo"><span>HUMAN EXPERIENCE</span></div><div class="menu-system-orbit"><span class="menu-system-node node-1">'+data.nodes[0]+'</span><span class="menu-system-node node-2">'+data.nodes[1]+'</span><span class="menu-system-node node-3">'+data.nodes[2]+'</span><span class="menu-system-node node-4">'+data.nodes[3]+'</span><span class="menu-system-core"><b>MEDIHIM</b><small>CONNECT · ORCHESTRATE</small></span></div><div class="menu-system-result"><small>CREATED VALUE</small><strong>'+data.result+'</strong></div>';
    stage.appendChild(map);
  });
})();