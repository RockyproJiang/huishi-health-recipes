// Sport & Plan Module V2 —— 满屏自适应 / 组数训练 / 功法详情
(function() {
  "use strict";

  var SPORTS = [
    {id:"run",   name:"跑步", icon:"fa-person-running",  rate:10.2, clr:"#E74C3C", img:"s.run.land.jpg",   tip:"建议配速6-8min/km，心率控制在最大心率的70%"},
    {id:"bike",  name:"骑车", icon:"fa-bicycle",         rate:8.5,  clr:"#2ECC71", img:"s.bike.land.jpg",  tip:"座位高度以脚跟踩踏板最低点微屈为宜"},
    {id:"weight",name:"举重", icon:"fa-dumbbell",        rate:6.8,  clr:"#3498DB", img:"s.weight.land.jpg", tip:"每组之间休息60-90秒，动作标准优先于重量"},
    {id:"swim",  name:"游泳", icon:"fa-person-swimming", rate:11.5, clr:"#1ABC9C", img:"s.swim.land.jpg",  tip:"下水前热身5分钟，每25分钟休息补水"},
    {id:"yoga",  name:"瑜伽", icon:"fa-spa",             rate:4.5,  clr:"#9B59B6", img:"s.yoga.land.jpg",  tip:"空腹练习，动作以不痛为度，配合深呼吸"},
    {id:"walk",  name:"健走", icon:"fa-person-walking",  rate:5.6,  clr:"#F39C12", img:"s.walk.land.jpg",  tip:"步频每分钟110-130步，抬头挺胸收腹"}
  ];

  // 功法图片映射（plan.id -> 图片文件名）
  var EX_IMG = {
    wuqinxi: "f.animal.jpg",
    liuzijue: "f.six.jpg",
    yijinjing: "f.yi.jpg",
    taichi: "f.taichi.jpg",
    jingang: "f.eight.jpg",
    zhanzhuang: "f.stand.jpg",
    yoga_sun: "f.yoga.jpg",
    shierduanjin: "f.knock.jpg",
    daojia: "f.daoeight.jpg",
    paida: "f.gor.jpg"
  };
  function exImg(id) {
    var f = EX_IMG[id];
    return f ? "url('/static/images/" + f + "')" : "";
  }

  var EX_COLORS = {
    wuqinxi:    {g:"linear-gradient(135deg,#FDEBD0,#E8C56D)", i:"fa-paw",         f:"#C4953A"},
    liuzijue:   {g:"linear-gradient(135deg,#D5F5E3,#7DCEA0)", i:"fa-wind",          f:"#4B8B6B"},
    yijinjing:  {g:"linear-gradient(135deg,#FADBD8,#E6A8A4)", i:"fa-dumbbell",      f:"#B55A50"},
    taichi:     {g:"linear-gradient(135deg,#D6EAF8,#7FB3D8)", i:"fa-yin-yang",      f:"#3A6B8C"},
    jingang:    {g:"linear-gradient(135deg,#E8DAEF,#C39BD3)", i:"fa-hand-fist",     f:"#6C3483"},
    zhanzhuang: {g:"linear-gradient(135deg,#FCF3CF,#F9E79F)", i:"fa-tree",          f:"#7D6608"},
    yoga_sun:   {g:"linear-gradient(135deg,#E0F7FA,#80DEEA)", i:"fa-spa",           f:"#0E6251"},
    shierduanjin:{g:"linear-gradient(135deg,#F5EEF8,#D2B4DE)",i:"fa-hands",         f:"#6C3483"},
    daojia:     {g:"linear-gradient(135deg,#FDEDEC,#F5B7B1)", i:"fa-mountain",      f:"#78281F"},
    paida:      {g:"linear-gradient(135deg,#FDEBD0,#F5CBA7)", i:"fa-hand-sparkles", f:"#935116"}
  };

  // 功法元数据（时长 / 难度 / 适宜人群 / 呼吸要领 / 注意事项）
  var EX_META = {
    wuqinxi:     {dur:"15-20分钟", level:"入门", suit:"全人群 · 五脏调理", breath:"呼吸自然深长，动作与气息相随", caution:"高血压者虎扑、鹿奔动作放缓，避免憋气"},
    liuzijue:    {dur:"12-15分钟", level:"入门", suit:"全人群 · 尤宜肝肺调理", breath:"鼻吸口呼，吐字悠长不发声", caution:"慢性呼吸道疾病急性期暂停练习"},
    yijinjing:   {dur:"20-25分钟", level:"中级", suit:"青中年 · 筋骨僵硬者", breath:"意随形动，自然呼吸不屏气", caution:"腰椎急性损伤期禁练；动作到位即可忌蛮力"},
    taichi:      {dur:"15-25分钟", level:"入门~中级", suit:"全人群 · 平衡与放松", breath:"深长均匀的腹式呼吸，起吸落呼", caution:"膝盖微屈不超过脚尖，弓步重心勿过深"},
    jingang:     {dur:"约20分钟",  level:"中级", suit:"中老年 · 气血不畅者", breath:"提踵吸气，落踵呼气，配合用力", caution:"饭后1小时再练；练后喝温水休息片刻"},
    zhanzhuang:  {dur:"10-30分钟", level:"入门", suit:"失眠、体虚 · 静养人群", breath:"自然呼吸，意守丹田渐入静", caution:"膝盖不超过脚尖；出现头晕即收功休息"},
    yoga_sun:    {dur:"15-20分钟", level:"中级", suit:"有瑜伽基础 · 提升柔韧", breath:"一呼一吸对应一式，不憋气", caution:"腕、肩伤者减量；脊柱侧弯者先咨询教练"},
    shierduanjin:{dur:"15-20分钟", level:"入门", suit:"中老年久坐 · 宁神固肾", breath:"动作缓慢，配合呼吸咬牙叩齿", caution:"高血压者低头、弯腰动作放缓减轻"},
    daojia:      {dur:"约18分钟",  level:"中级", suit:"久坐族 · 腰颈僵硬", breath:"起则吸气，落则呼气，气沉丹田", caution:"饭后不宜立即练习；腰部不适减小幅度"},
    paida:       {dur:"10-15分钟", level:"入门", suit:"循环不佳 · 手脚冰凉", breath:"拍打时配合呼气，放松自然", caution:"饭后1小时内不拍打腰腹；有出血倾向者慎做"}
  };

  var timerId = null, timerCtx = null, planSt = null, gfTimerCtx = { idx: -1, sec: 0, iv: null };

  // 解析功法式子内容：编号动作行 + 功效行（此前丢失导致 stage 渲染抛错）
  function gfwParse(content) {
    var lines = String(content || "").split(/\n+/).map(function(s){ return s.trim(); }).filter(Boolean);
    var actions = [], effect = "";
    lines.forEach(function(line) {
      if (/^(功效|作用)[：:]/.test(line)) {
        effect = line.replace(/^(功效|作用)[：:]\s*/, "");
      } else if (/^\d+[\.、]/.test(line) || !actions.length) {
        actions.push(line);
      } else {
        actions[actions.length - 1] += line;
      }
    });
    return { actions: actions, effect: effect };
  }
  // 停止功法计时器（丢失会导致 openPlanDetail 抛错、功法进不去）
  function stopGfTimer() {
    if (gfTimerCtx && gfTimerCtx.iv) { clearInterval(gfTimerCtx.iv); gfTimerCtx.iv = null; }
    var play = document.getElementById("gfwTPlay");
    if (play) play.innerHTML = '<i class="fas fa-play"></i>';
  }

  function pad(n, d) { return String(Math.floor(n / d)).padStart(2, "0"); }
  function fmt(sec) { return pad(sec, 3600) + ":" + pad(sec % 3600, 60) + ":" + pad(sec % 60, 1); }
  function esc(str) {
    return String(str == null ? "" : str).replace(/[&<>"']/g, function(c) {
      return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];
    });
  }

  // ================= 主初始化 =================
  window.initSportModule = function() {
    var c = document.getElementById("sportContainer");
    if (!c) return;
    c.innerHTML =
      '<div class="sp2-tabs">'+
        '<div class="sp2-tab active" id="tabSport"><i class="fas fa-fire-alt"></i> 运动打卡</div>'+
        '<div class="sp2-tab" id="tabPlan"><i class="fas fa-calendar-check"></i> 养生功法计划</div>'+
      '</div>'+
      '<div id="sportGrid"></div>'+
      '<div id="planGrid" style="display:none;"></div>'+
      '<div id="execView" style="display:none; flex:1; min-height:0; overflow:hidden;"></div>';
    renderSportCards();
    renderPlanCards();
    document.getElementById("tabSport").onclick = function(){showTab("sport");};
    document.getElementById("tabPlan").onclick = function(){showTab("plan");};
  };

  // ================= 六大运动卡（满屏 3x2 / 宽屏 6x1）=================
  function renderSportCards() {
    var g = document.getElementById("sportGrid");
    g.className = "sp2-grid-sports"; g.innerHTML = "";
    SPORTS.forEach(function(s) {
      var d = document.createElement("div");
      d.className = "sp2-sport-card";
      d.style.setProperty("--sc", s.clr);
      var est = Math.round(s.rate * 30); // 30分钟预估消耗
      var fallback = " onerror=\"this.classList.add('error-fallback'); this.style.backgroundImage='radial-gradient(circle at 70% 30%, #E8DFD0, #C4A882)';\"";
      d.innerHTML =
        '<div class="sp2-img" style="background-image:url(\'/static/images/'+s.img+'\');"'+fallback+'></div>'+
        '<div class="sp2-img-mask"></div>'+
        '<div class="sp2-corner-ico"><i class="fas '+s.icon+'"></i></div>'+
        '<div class="sp2-img-body">'+
          '<div style="min-width:0;">'+
            '<div class="sp2-sport-name">'+s.name+'</div>'+
            '<div class="sp2-sport-tip">'+esc(s.tip)+'</div>'+
          '</div>'+
          '<div class="sp2-sport-burn">30分钟约 '+est+' kcal</div>'+
        '</div>';
      d.style.backgroundImage = "url('/static/images/" + s.img + "')";
      d.onclick = function(){startSport(s);};
      g.appendChild(d);
    });
  }

  // ================= 十大功法卡（满屏自适应网格）=================
  function renderPlanCards() {
    var g = document.getElementById("planGrid");
    g.className = "sp2-grid-plans"; g.innerHTML = "";
    if (!window.EXERCISE_PLANS && typeof EXERCISE_PLANS === "undefined") return;
    var plans = window.EXERCISE_PLANS || EXERCISE_PLANS;
    plans.forEach(function(p) {
      var cl = EX_COLORS[p.id] || EX_COLORS.taichi;
      var meta = EX_META[p.id] || {};
      var d = document.createElement("div");
      d.className = "sp2-plan-card";
      d.innerHTML =
        '<div class="pl-bg" style="background-image:'+exImg(p.id)+';"></div>'+
        '<div class="pl-mask"></div>'+
        '<div class="pl-corner" style="--gf-c:'+cl.f+';"><i class="fas '+cl.i+'"></i></div>'+
        '<div class="sp2-plan-info">'+
          '<div class="sp2-plan-name">'+esc(p.name)+'</div>'+
          '<div class="sp2-plan-desc">'+(meta.dur ? meta.dur+' · ' : '')+esc(String(p.desc).slice(0,22))+'</div>'+
        '</div>';
      d.onclick = function(){openPlanDetail(p);};
      g.appendChild(d);
    });
  }

  function showTab(mode) {
    var sp = document.getElementById("sportPage");
    if (sp && !planSt) sp.classList.remove("in-detail");
    var s = mode === "sport";
    document.getElementById("sportGrid").style.display = s ? "grid" : "none";
    document.getElementById("planGrid").style.display = s ? "none" : "grid";
    var ev = document.getElementById("execView");
    if (ev) ev.style.display = "none";
    document.getElementById("tabSport").classList.toggle("active", s);
    document.getElementById("tabPlan").classList.toggle("active", !s);
  }
  window.showTab = showTab;

  // ================= 运动详情（组数训练 + 计时器）=================
  function startSport(sport) {
    if (timerId) {clearInterval(timerId); timerId = null;}
    timerCtx = {data:sport, elapsed:0, running:false, sets:3, setTarget:10, setDone:0, restSec:60, resting:false};
    document.getElementById("sportGrid").style.display = "none";
    document.getElementById("planGrid").style.display = "none";
    var v = document.getElementById("execView");
    v.style.display = "block";
    v.scrollTop = 0;
    document.getElementById("sportPage").classList.add("in-detail");
    v.innerHTML =
      '<div class="sport-detail-v2">'+
        '<div class="sd-hero" style="--sd-c1:'+sport.clr+';">'+
          '<div class="sd-bg" style="background-image:url(\'/static/images/'+sport.img+'\');" onerror="this.style.display=\'none\'"></div>'+
          '<div class="sd-mask"></div>'+
          '<div class="sd-inner">'+
            '<button class="sd-back" onclick="exitSportDetail()" title="返回列表"><i class="fas fa-arrow-left"></i></button>'+
            '<div class="sd-ico-badge"><i class="fas '+sport.icon+'"></i></div>'+
            '<div style="flex:1; min-width:0;">'+
              '<div class="sd-name">'+sport.name+'训练</div>'+
              '<div class="sd-sub">'+sport.rate+' kcal/分钟 · 组间休息 60 秒</div>'+
              '<div class="sd-tip">💡 '+esc(sport.tip)+'</div>'+
            '</div>'+
            '<button class="sd-rec-btn" onclick="switchToPage(\'sportRecordPage\')"><i class="fas fa-history"></i> 近期记录</button>'+
          '</div>'+
        '</div>'+
        '<div class="sd-stats-row">'+
          '<div class="sd-stat"><b id="sdSetNow">1</b><span>当前组</span></div>'+
          '<div class="sd-stat"><b id="sdSetTotal">3</b><span>总组数</span></div>'+
          '<div class="sd-stat"><b id="sdCalDisplay">0.0</b><span>千卡消耗</span></div>'+
          '<div class="sd-stat"><b id="sdTotalMin">0</b><span>累计(分钟)</span></div>'+
        '</div>'+
        '<div class="sd-grid2">'+
          '<div class="sd-panel">'+
            '<div class="sd-panel-title"><i class="fas fa-stopwatch"></i> 训练计时</div>'+
            '<div class="sd-timer-big" id="timerDisplay">00:00:00</div>'+
            '<div class="sd-timer-sub">本组目标 <b style="color:'+sport.clr+';" id="sdTargetLbl">10</b> 分钟 · 组间休息 <b id="sdRestLbl" style="color:#C75C3A;">-</b></div>'+
            '<div class="sp-timer-ctrls">'+
              '<button class="sp-btn-circle" id="btnReset"><i class="fas fa-undo"></i></button>'+
              '<button class="sp-btn-circle sp-btn-play" id="btnPlay"><i class="fas fa-play"></i></button>'+
              '<button class="sp-btn-circle" id="btnPause"><i class="fas fa-pause"></i></button>'+
              '<button class="sp-btn-circle" id="btnSetDone" title="完成本组"><i class="fas fa-check"></i></button>'+
            '</div>'+
            '<div class="sp-presets" id="presetBtns"></div>'+
          '</div>'+
          '<div class="sd-panel">'+
            '<div class="sd-panel-title"><i class="fas fa-layer-group"></i> 组数训练</div>'+
            '<div class="sd-sets-row">'+
              '<div class="sd-set-ctl">组数 <button class="sd-set-btn" id="sdSetMinus">−</button><span class="sd-set-val" id="sdSetVal">3</span><button class="sd-set-btn" id="sdSetPlus">＋</button></div>'+
              '<div class="sd-set-ctl">每组 <button class="sd-set-btn" id="sdTgtMinus">−</button><span class="sd-set-val" id="sdTgtVal">10</span><button class="sd-set-btn" id="sdTgtPlus">＋</button><span>分钟</span></div>'+
            '</div>'+
            '<div class="sd-set-bar" id="sdSetDots"></div>'+
          '</div>'+
        '</div>'+
        '<div class="sd-actions">'+
          '<button class="btn-outline-gold" id="btnJoin"><i class="fas fa-plus"></i> 加入计划</button>'+
          '<button class="btn-gold" id="btnSave"><i class="fas fa-save"></i> 保存记录</button>'+
          '<button class="btn-share" id="btnShare"><i class="fas fa-share-nodes"></i> 分享</button>'+
        '</div>'+
        '<div class="sd-rec-panel" id="inlineRecs"></div>'+
      '</div>';
    renderPresets();
    renderSetDots();
    updateTimerDisplay();
    loadInlineRecords();
    document.getElementById("btnPlay").onclick = function() {
      if (!timerCtx || timerCtx.running) return;
      timerCtx.running = true;
      document.getElementById("timerDisplay").classList.add("running");
      timerId = setInterval(tickTimer, 1000);
    };
    document.getElementById("btnPause").onclick = function() {
      if (!timerCtx) return; timerCtx.running = false;
      if (timerId){clearInterval(timerId);timerId=null;}
      document.getElementById("timerDisplay").classList.remove("running");
    };
    document.getElementById("btnReset").onclick = function() {
      if (!timerCtx) return; timerCtx.running = false;
      if (timerId){clearInterval(timerId);timerId=null;}
      timerCtx.elapsed = 0;
      document.getElementById("timerDisplay").classList.remove("running");
      updateTimerDisplay();
    };
    document.getElementById("btnSetDone").onclick = finishSet;
    document.getElementById("sdSetMinus").onclick = function(){chSets(-1);};
    document.getElementById("sdSetPlus").onclick = function(){chSets(1);};
    document.getElementById("sdTgtMinus").onclick = function(){chTarget(-5);};
    document.getElementById("sdTgtPlus").onclick = function(){chTarget(5);};
    window.exitSportDetail = function(){ if(timerId){clearInterval(timerId);timerId=null;} timerCtx=null; document.getElementById("sportPage").classList.remove("in-detail"); showTab("sport"); };
    document.getElementById("btnJoin").onclick = function() {
      if (!timerCtx||!timerCtx.data) return;
      localStorage.setItem("exercise_plan", timerCtx.data.name);
      var e = document.getElementById("homeExercise"); if (e) e.textContent = timerCtx.data.name;
      alert(timerCtx.data.name + " 已添加为今日运动计划！");
    };
    document.getElementById("btnSave").onclick = saveSportRecord;
    document.getElementById("btnShare").onclick = function() {
      if (!timerCtx || !timerCtx.data) return;
      var mins = Math.round(timerCtx.elapsed / 60);
      if (window.openPublishModal) {
        openPublishModal(timerCtx.data.name, "");
        setTimeout(function(){
          var t = document.getElementById("pubTitle");
          var c = document.getElementById("pubContent");
          if (t && !t.value) t.value = "今日" + timerCtx.data.name + mins + "分钟打卡！";
          if (c && !c.value) c.value = "刚完成一组" + timerCtx.data.name + "训练，消耗约" + (timerCtx.data.rate * timerCtx.elapsed / 60).toFixed(0) + "千卡，感觉身体被点燃了🔥 #运动打卡";
        }, 150);
      } else alert("分享功能加载中");
    };
  }

  function chSets(d) {
    if (!timerCtx) return;
    timerCtx.sets = Math.max(1, Math.min(10, timerCtx.sets + d));
    document.getElementById("sdSetVal").textContent = timerCtx.sets;
    document.getElementById("sdSetTotal").textContent = timerCtx.sets;
    renderSetDots(); updateTimerDisplay();
  }
  function chTarget(d) {
    if (!timerCtx) return;
    timerCtx.setTarget = Math.max(5, Math.min(60, timerCtx.setTarget + d));
    document.getElementById("sdTgtVal").textContent = timerCtx.setTarget;
    document.getElementById("sdTargetLbl").textContent = timerCtx.setTarget;
    renderPresets();
  }
  function renderSetDots() {
    var bar = document.getElementById("sdSetDots"); if (!bar || !timerCtx) return;
    var html = "";
    for (var i = 0; i < timerCtx.sets; i++) {
      var cls = i < timerCtx.setDone ? "ok" : (i === timerCtx.setDone ? "cur" : "");
      html += '<span class="sd-set-dot '+cls+'">第'+(i+1)+'组</span>';
    }
    bar.innerHTML = html;
    var setNow = document.getElementById("sdSetNow");
    if (setNow) setNow.textContent = Math.min(timerCtx.setDone + 1, timerCtx.sets);
  }
  function finishSet() {
    if (!timerCtx) return;
    if (timerCtx.setDone >= timerCtx.sets) { alert("所有组数已完成！点击「保存记录」存档吧"); return; }
    timerCtx.setDone++;
    timerCtx.elapsed = 0;
    timerCtx.running = false;
    if (timerId) {clearInterval(timerId); timerId = null;}
    document.getElementById("timerDisplay").classList.remove("running");
    renderSetDots(); updateTimerDisplay();
    if (timerCtx.setDone >= timerCtx.sets) alert("🎉 全部 " + timerCtx.sets + " 组完成！本次累计 " + Math.round(totalSetSeconds()/60) + " 分钟，快保存记录吧");
  }
  function totalSetSeconds() { return timerCtx ? timerCtx.setDone * timerCtx.setTarget * 60 + timerCtx.elapsed : 0; }

  function tickTimer() {
    if (!timerCtx || !timerCtx.running) return;
    timerCtx.elapsed++;
    // 组间休息倒计时结束提示
    if (timerCtx.resting) {
      var r = document.getElementById("sdRestLbl");
      if (r) {
        var left = timerCtx.restSec - (timerCtx.elapsed % 999);
      }
    }
    if (timerCtx.setTarget * 60 > 0 && timerCtx.elapsed >= timerCtx.setTarget * 60) {
      finishSet();
      return;
    }
    updateTimerDisplay();
  }

  function renderPresets() {
    var r = document.getElementById("presetBtns");
    if (!r) return;
    r.innerHTML = [5, 10, 15, 20, 30, 45].map(function(m){
      return '<div class="sp-preset" data-s="'+(m*60)+'">'+m+' 分钟</div>';
    }).join("");
    r.querySelectorAll(".sp-preset").forEach(function(p){
      p.onclick = function(){
        if(!timerCtx) return;
        timerCtx.elapsed = parseInt(this.dataset.s);
        updateTimerDisplay();
        if (timerCtx.elapsed >= timerCtx.setTarget * 60) finishSet();
      };
    });
  }

  function updateTimerDisplay() {
    if (!timerCtx) return;
    var s = timerCtx.elapsed;
    document.getElementById("timerDisplay").textContent = fmt(s);
    var total = totalSetSeconds();
    document.getElementById("sdCalDisplay").textContent = (timerCtx.data.rate * total / 60).toFixed(1);
    document.getElementById("sdTotalMin").textContent = Math.round(total / 60);
  }

  function saveSportRecord() {
    if (!timerCtx) return;
    var total = totalSetSeconds();
    if (total < 5) { alert("请先运动至少5秒！"); return; }
    var cals = (timerCtx.data.rate * total / 60).toFixed(1);
    fetch("/save_exercise", {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({type: timerCtx.data.id, name: timerCtx.data.name, duration_seconds: total, calories: parseFloat(cals), award_points: true})
    }).then(function(r){return r.json()}).then(function(d){
      if (d.success) { alert("保存成功！+"+(d.points_added||20)+" 积分"); loadInlineRecords(); refreshHomeStatsSafe(); }
    }).catch(function(e){ alert("保存失败：" + e); });
  }
  function refreshHomeStatsSafe() { if (typeof refreshHomeStats === "function") refreshHomeStats(); if (typeof loadUserData === "function") loadUserData(); }

  window.loadInlineRecords = function() {
    var d = document.getElementById("inlineRecs"); if (!d) return;
    fetch("/get_exercise_records").then(function(r){return r.json()}).then(function(data){
      var recs = data.records || [];
      var ico={run:"fa-person-running",bike:"fa-bicycle",weight:"fa-dumbbell",swim:"fa-person-swimming",yoga:"fa-spa",walk:"fa-person-walking"};
      if (!recs.length){ d.innerHTML = '<div class="sp-rec-title">📈 近期记录</div><div style="font-size:0.74rem;color:#8C7B6B;padding:6px 0;">暂无记录，完成一次运动后保存吧</div>'; return; }
      var totalMin = 0, totalCal = 0;
      recs.forEach(function(r){ totalMin += Math.round((r.duration_seconds||0)/60); totalCal += parseFloat(r.calories||0); });
      d.innerHTML =
        '<div class="sp-rec-title" style="margin-bottom:0;"><span>📈 近期记录 · 累计 '+totalMin+' 分钟 / '+totalCal.toFixed(0)+' kcal</span><span class="srp-view-btn" onclick="switchToPage(\'sportRecordPage\')">查看详情 ›</span></div>';
    });
  };

  function openPlanDetail(plan) {
    if (timerId) { clearInterval(timerId); timerId = null; }
    stopGfTimer();
    var steps = plan.steps || [];
    planSt = {
      plan: plan, steps: steps,
      done: steps.map(function(){ return false; }),
      stepSec: steps.map(function(){ return 0; }),
      cur: 0
    };
    document.getElementById("sportGrid").style.display = "none";
    document.getElementById("planGrid").style.display = "none";
    var v = document.getElementById("execView");
    v.style.display = "block";
    v.scrollTop = 0;
    document.getElementById("sportPage").classList.add("in-detail");
    var cl = EX_COLORS[plan.id] || EX_COLORS.taichi;
    var meta = EX_META[plan.id] || {};
    v.innerHTML =
      '<div class="gfw">'+
        '<div class="gfw-side">'+
          '<div class="gfw-side-title"><i class="fas fa-list-check"></i> 练习队列</div>'+
          '<div class="gfw-side-list" id="gfwSideList"></div>'+
          (meta.breath ? '<div class="gf-tips-card" style="margin-top:10px;"><b>🫁 呼吸要领：</b>'+esc(meta.breath)+'</div>' : '')+
          (meta.caution ? '<div class="gf-tips-card" style="margin-top:8px;"><b>⚠️ 注意事项：</b>'+esc(meta.caution)+'</div>' : '')+
        '</div>'+
        '<div class="gfw-main">'+
          '<div class="gfw-hero" style="background:'+cl.g+';">'+
            '<div class="gfw-hero-bg" style="background-image:'+exImg(plan.id)+';"></div>'+
            '<div class="gfw-hero-mask"></div>'+
            '<div class="gfw-hero-inner">'+
              '<div style="width:44px; height:44px; border-radius:14px; background:rgba(255,255,255,.85); display:flex; align-items:center; justify-content:center; font-size:1.2rem; flex-shrink:0;"><i class="fas '+cl.i+'" style="color:'+cl.f+';"></i></div>'+
              '<div style="flex:1; min-width:0;">'+
                '<div class="gfw-title">'+esc(plan.name)+'</div>'+
                '<div class="gfw-hero-sub">'+
                  (meta.dur ? '<span>'+meta.dur+'</span>' : '')+
                  (meta.level ? '<span>难度 '+meta.level+'</span>' : '')+
                  '<span>共 '+steps.length+' 式</span>'+
                '</div>'+
              '</div>'+
              '<button class="gfw-close-btn" id="gfwExitBtn" title="退出练习"><i class="fas fa-xmark"></i></button>'+
            '</div>'+
            '<div class="gfw-progress-row">'+
              '<span class="gfw-progress-txt" id="gfwProgressTxt">1 / '+steps.length+'</span>'+
              '<div class="dd-progress-track" style="flex:1;"><div class="dd-progress-fill" id="gfwProgressBar" style="width:0%"></div></div>'+
              '<span class="gfw-progress-txt" id="gfwProgressPct">0%</span>'+
            '</div>'+
          '</div>'+
          '<div class="gfw-stage" id="gfwStage"></div>'+
        '</div>'+
      '</div>';
    document.getElementById("gfwExitBtn").onclick = function(){ stopGfTimer(); planSt = null; document.getElementById("sportPage").classList.remove("in-detail"); showTab("plan"); };
    renderGfwStep();
  }

  function gfwTotalSec() {
    return planSt ? planSt.stepSec.reduce(function(s, n){ return s + n; }, 0) : 0;
  }

  function renderGfwSide() {
    var box = document.getElementById("gfwSideList");
    if (!box || !planSt) return;
    box.innerHTML = planSt.steps.map(function(st, i) {
      var cls = planSt.done[i] ? "ok" : (i === planSt.cur ? "cur" : "");
      var chk = planSt.done[i]
        ? '<span class="gfw-side-check ok"><i class="fas fa-check"></i></span>'
        : '<span class="gfw-side-check">'+(i+1)+'</span>';
      return '<div class="gfw-side-item '+cls+'" onclick="window._gfwJump('+i+')">'+chk+
        '<div style="flex:1; min-width:0;"><div class="gfw-side-name">'+esc(st.title)+'</div></div>'+
      '</div>';
    }).join("");
  }

  window._gfwJump = function(i) {
    if (!planSt || planSt.done[i]) { if (planSt) { planSt.cur = i; renderGfwStep(); } return; }
    if (Math.abs(i - planSt.cur) > 1) { alert("请按顺序练习，完成当前式后自动进入下一式"); return; }
    planSt.cur = i; renderGfwStep();
  };

  function renderGfwStep() {
    if (!planSt) return;
    var i = planSt.cur, st = planSt.steps[i], n = planSt.steps.length;
    var doneCount = planSt.done.filter(Boolean).length;
    var pct = Math.round(doneCount / n * 100);
    var bar = document.getElementById("gfwProgressBar");
    if (bar) bar.style.width = pct + "%";
    var pt = document.getElementById("gfwProgressTxt"); if (pt) pt.textContent = (i+1) + " / " + n;
    var pp = document.getElementById("gfwProgressPct"); if (pp) pp.textContent = pct + "%";
    renderGfwSide();
    var stage = document.getElementById("gfwStage");
    if (!stage) return;
    var parsed = gfwParse(st.content);
    var doneCls = planSt.done[i] ? " is-done" : "";
    stage.innerHTML =
      '<div class="gfw-card'+doneCls+'">'+
        '<div class="gfw-card-head">'+
          '<span class="gfw-badge">第 '+(i+1)+' 式 · 共 '+n+' 式</span>'+
          (planSt.done[i] ? '<span class="gfw-done-tag"><i class="fas fa-circle-check"></i> 已完成</span>' : '')+
        '</div>'+
        '<div class="gfw-step-name">'+esc(st.title)+'</div>'+
        '<div class="gfw-actions">'+
          parsed.actions.map(function(a, k) {
            var m = a.match(/^(\d+)[\.、]\s*(.*)$/);
            var no = m ? m[1] : (k+1);
            var txt = m ? m[2] : a;
            return '<div class="gfw-act"><b class="no">'+no+'</b><span>'+esc(txt)+'</span></div>';
          }).join("")+
        '</div>'+
        (parsed.effect ? '<div class="gfw-effect"><b>🌿 功效：</b>'+esc(parsed.effect)+'</div>' : '')+
        '<div class="gfw-timer">'+
          '<div style="font-size:0.64rem; opacity:.8; letter-spacing:2px; margin-bottom:2px;">本式练习计时</div>'+
          '<div class="gfw-timer-display" id="gfwTimerDisplay">00:00</div>'+
          '<div class="gfw-timer-btns">'+
            '<button class="gfw-cbtn" id="gfwTReset" title="归零"><i class="fas fa-rotate-left"></i></button>'+
            '<button class="gfw-cbtn play" id="gfwTPlay"><i class="fas fa-play"></i></button>'+
            '<button class="gfw-cbtn" id="gfwTPause"><i class="fas fa-pause"></i></button>'+
          '</div>'+
          '<div class="gfw-presets">'+[30,45,60,90].map(function(s){ return '<span class="gfw-preset" data-s="'+s+'">'+s+'s</span>'; }).join('')+'</div>'+
        '</div>'+
        '<div class="gfw-controls">'+
          '<button class="btn-outline-gold" id="gfwPrev" '+(i===0?'disabled style="opacity:.45;"':'')+'><i class="fas fa-arrow-left"></i> 上一式</button>'+
          (planSt.done[i]
            ? '<button class="btn-outline-gold" id="gfwComplete" style="opacity:.6;"><i class="fas fa-check"></i> 已完成</button>'
            : '<button class="btn-gold" id="gfwComplete"><i class="fas fa-check"></i> 完成本式</button>')+
          '<button class="btn-gold" id="gfwNext" '+(i===n-1?'style="opacity:.45;"':'')+'><i class="fas fa-arrow-right"></i> 下一式</button>'+
        '</div>'+
      '</div>';
    // ---- 计时器 ----
    var display = document.getElementById("gfwTimerDisplay");
    function paint() { var s = gfTimerCtx.sec; display.textContent = pad(s, 60) + ":" + pad(s % 60, 1); }
    paint();
    document.getElementById("gfwTPlay").onclick = function() {
      if (gfTimerCtx.iv) return;
      gfTimerCtx.iv = setInterval(function() { gfTimerCtx.sec++; paint(); }, 1000);
      this.innerHTML = '<i class="fas fa-play"></i>';
    };
    document.getElementById("gfwTPause").onclick = function() {
      if (gfTimerCtx.iv) { clearInterval(gfTimerCtx.iv); gfTimerCtx.iv = null; }
      document.getElementById("gfwTPlay").innerHTML = '<i class="fas fa-play"></i>';
    };
    document.getElementById("gfwTReset").onclick = function() {
      gfTimerCtx.sec = 0; paint();
      if (gfTimerCtx.iv) { clearInterval(gfTimerCtx.iv); gfTimerCtx.iv = null; }
    };
    stage.querySelectorAll(".gfw-preset").forEach(function(ch) {
      ch.onclick = function() {
        gfTimerCtx.sec = parseInt(this.dataset.s);
        paint();
      };
    });
    // ---- 导航 ----
    var prev = document.getElementById("gfwPrev");
    if (prev && i > 0) prev.onclick = function() { planSt.cur--; renderGfwStep(); };
    var complete = document.getElementById("gfwComplete");
    if (complete && !planSt.done[i]) complete.onclick = function() { gfwFinishStep(i); };
    var next = document.getElementById("gfwNext");
    if (next) next.onclick = function() {
      if (i < n - 1) {
        if (!planSt.done[i]) { planSt.stepSec[i] = Math.max(gfTimerCtx.sec, planSt.stepSec[i] || 0); planSt.done[i] = true; gfTimerCtx = { idx: -1, sec: 0, iv: null }; if (planSt.done.every(function(d){return d;})) { renderGfwDone(); return; } }
        planSt.cur = i + 1; renderGfwStep();
      } else { if (!planSt.done[i]) gfwFinishStep(i); else renderGfwDone(); }
    };
  }

  function gfwFinishStep(i) {
    if (gfTimerCtx.iv) { clearInterval(gfTimerCtx.iv); gfTimerCtx.iv = null; }
    planSt.stepSec[i] = Math.max(gfTimerCtx.sec, planSt.stepSec[i] || 0);
    planSt.done[i] = true;
    gfTimerCtx = { idx: -1, sec: 0, iv: null };
    var n = planSt.steps.length;
    if (planSt.done.every(function(d){ return d; })) { renderGfwDone(); return; }
    // 短暂庆祝后自动进入下一式（做完一个再进行下一个）
    var stage = document.getElementById("gfwStage");
    if (stage) {
      var card = stage.querySelector(".gfw-card");
      if (card) card.classList.add("is-done");
    }
    setTimeout(function() {
      if (!planSt) return;
      planSt.cur = Math.min(i + 1, n - 1);
      renderGfwStep();
    }, 550);
  }

  function renderGfwDone() {
    var stage = document.getElementById("gfwStage");
    if (!stage || !planSt) return;
    var bar = document.getElementById("gfwProgressBar");
    if (bar) bar.style.width = "100%";
    var pp = document.getElementById("gfwProgressPct"); if (pp) pp.textContent = "100%";
    var pt = document.getElementById("gfwProgressTxt"); if (pt) pt.textContent = planSt.steps.length + " / " + planSt.steps.length;
    var total = gfwTotalSec();
    var kcal = (4.5 * Math.max(total, 300) / 60).toFixed(1);
    var cl = EX_COLORS[planSt.plan.id] || EX_COLORS.taichi;
    stage.innerHTML =
      '<div class="gfw-card gfw-done-card">'+
        '<div class="gfw-done-ico" style="background:'+cl.g+';"><i class="fas fa-trophy" style="color:'+cl.f+';"></i></div>'+
        '<div class="gfw-done-title">🎉 恭喜完成「'+esc(planSt.plan.name)+'」</div>'+
        '<div class="gfw-done-sub">全套 '+planSt.steps.length+' 式动作已全部练完，坚持就是最好的养生</div>'+
        '<div class="gfw-done-stats">'+
          '<div class="gfw-dstat"><b>'+planSt.steps.length+'</b><span>完成式数</span></div>'+
          '<div class="gfw-dstat"><b>'+Math.round(total/60)+'</b><span>练习分钟</span></div>'+
          '<div class="gfw-dstat"><b>'+kcal+'</b><span>约消耗kcal</span></div>'+
        '</div>'+
        '<div class="gfw-controls" style="margin-top:6px;">'+
          '<button class="btn-outline-gold" id="gfwAgain"><i class="fas fa-rotate-right"></i> 再练一遍</button>'+
          '<button class="btn-gold" id="gfwSave"><i class="fas fa-save"></i> 保存练习记录</button>'+
        '</div>'+
      '</div>';
    document.getElementById("gfwAgain").onclick = function() {
      planSt.done = planSt.steps.map(function(){ return false; });
      planSt.stepSec = planSt.steps.map(function(){ return 0; });
      planSt.cur = 0; renderGfwStep();
    };
    document.getElementById("gfwSave").onclick = saveGongfaRecord;
  }

  function saveGongfaRecord() {
    if (!planSt) return;
    var doneCount = planSt.done.filter(Boolean).length;
    if (doneCount === 0) { alert("请至少完成一式再保存记录"); return; }
    var dur = Math.max(300, gfwTotalSec()); // 按实际计时，至少5分钟
    fetch("/save_exercise", {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({type: planSt.plan.id, name: planSt.plan.name, duration_seconds: dur, calories: 4.5 * dur / 60, award_points: true})
    }).then(function(r){return r.json()}).then(function(d){
      if (d.success) { alert("练习记录已保存！+"+(d.points_added||20)+" 积分"); refreshHomeStatsSafe(); }
    });
  }

  // ================= 兼容旧入口 =================
  window.sportSM = {
    loadInlineRecords: loadInlineRecords,
    openPlanDetail: openPlanDetail,
    showPlanDetail: function(p) { switchToPageSafe("sportPage"); showTab("plan"); openPlanDetail(p); },
    showTab: showTab
  };
  function switchToPageSafe(id) {
    if (typeof window.switchToPage === "function") window.switchToPage(id);
    else if (typeof window.setActivePage === "function") window.setActivePage(id);
  }
})();
