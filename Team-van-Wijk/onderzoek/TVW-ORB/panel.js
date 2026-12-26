{
  const study = /*DATA*/null;
  const box = node("section",{class:"panel breed","data-deel":"orb-review"});
  box.append(node("h2",{},"Onafhankelijke controle · M15"),
    node("p",{},study.events+" uitbraken onderzocht · "+study.variants+" reeksen · "+study.folds+" voortschrijdende toetsen"),
    node("p",{},"2023–18 december 2026 · vier uur instaptijd · hogere kosten · 0,50% per trade. Geen demobewijs. Geen aanpassing van de handelsregels."));
  const select = node("select",{"aria-label":"Onderzoekssessie"});
  for (const [id,label] of [["Tokyo","Tokio 09.00"],["London","Londen 08.00"],["NY","New York 08.00"],["NYSE","New York 09.30"]])
    select.append(node("option",{value:id},label));
  const results = node("div",{});
  function updateReview(){
    results.replaceChildren();
    for(const r of study.reference.filter(r=>r.session===select.value)){
      const prop=study.prop.find(q=>q.session===r.session && q.tp===r.tp);
      const name=r.mode==="base"?"Basis zonder extra filters":"Met spreadgrens";
      results.append(node("p",{},name+" · "+r.tp+" · "+r.n+" trades · "+nl(r.winPct)+"% winst · gemiddeld "+nl(r.avgMonth)+"% per maand · geschatte terugval "+nl(r.ddPct)+"%"+(r.mode!=="base"&&prop?" · aparte challengeproef "+prop.passed+"/244":"")));
    }
  }
  select.value="NYSE";
  select.addEventListener("change",updateReview);
  updateReview();
  box.append(select,results);
  delen.vak.append(box);
}
