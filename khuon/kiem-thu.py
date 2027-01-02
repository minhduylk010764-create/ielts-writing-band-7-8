"""Kiểm thử trang bài tập Writing: python3 kiem-thu.py <file.html>. Chạy được cho mọi buổi có các phần khung, loi, tc, the, lap, viet, nop. Đặt NHAP=<file json> để bắt đầu với một bản nháp có sẵn."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
F=os.path.abspath(sys.argv[1]); RA=sys.argv[2] if len(sys.argv)>2 else "/tmp/anh-kiem-thu"; os.makedirs(RA,exist_ok=True)
STUB="""window.G=[];window.HOI=[];window.claude={use:async n=>n==='db'?{doc:p=>({set:async d=>{G.push([p,d])}})}:n==='sample'?{json:async t=>{HOI.push(t);if(window.LOI_CODE)throw{code:LOI_CODE};
 return {tc:[{muc:"TR",dat:false,cau:"The fees was",nx:"<img src=x onerror=alert(1)> thiếu ví dụ",sua:"Add one example."},{muc:"CC",dat:true,bac:"8",cau:"câu bịa",nx:"Nối tốt.",sua:""},{muc:"TR",bac:7,cau:"The fees was",nx:"Nói hơi rộng.",sua:"many students"},{muc:"TR",bac:99,nx:"bậc lạ"}],loi:[{sai:"fees was",sua:"fees were",loai:"Hòa hợp chủ vị",vi:"<img src=x onerror=alert(1)> số nhiều"},{sai:"không có trong bài",sua:"x",loai:"Khác",vi:"bịa"}],y:"Nên nêu điểm chung ở câu đầu."}}}:null}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    pg=await (await b.new_context(viewport={"width":1280,"height":860})).new_page(); er=[]
    pg.on("pageerror",lambda e:er.append(str(e))); pg.on("console",lambda m:er.append(m.text) if m.type=="error" and "fonts.g" not in m.text and "ERR_" not in m.text else None)
    await pg.add_init_script(STUB)
    if os.environ.get("NHAP"): await pg.add_init_script("if(!localStorage.length){const d="+open(os.environ["NHAP"]).read()+";localStorage.setItem(d[0],JSON.stringify(d[1]))}")
    await pg.clock.install(); await pg.goto("file://"+F)
    P=await pg.evaluate("BAI.phan.map(p=>({id:p.id,kieu:p.kieu,ten:p.ten,o:p.o,thi:p.thi,hoi:p.hoi,viet:p.viet,trcc:p.trcc,cham:p.cham,lan2:p.lan2,gach:p.gach,nangSau:p.nangSau,lop:p.lop,trich:p.trich,moc:p.moc,sua:p.sua,gon:p.gon,an:p.an,vm:p.vm&&p.vm.ten,huong:p.huong,sodo:p.sodo,de:p.de&&p.de.replace(/<[^>]+>/g,' ').trim().slice(0,40),phut:[].concat(p.phut||0),yc0:p.yc&&p.yc[0].replace(/<[^>]+>/g,''),cau:p.cau,the:p.the&&p.the.length}))")
    anh=lambda k:pg.screenshot(path=f"{RA}/{k}.png",full_page=True)
    async def kiem_tc(x,ch):
      f=await pg.inner_text(f"#fb-{x}"); assert "Theo tiêu chí" in f and "thiếu ví dụ" in f and "Chưa đạt" in f and "câu bịa" not in f and await pg.evaluate(f"document.querySelectorAll('#fb-{x} img').length")==0,f
      if any(len(c)==4 for c in ch): assert "Mức 7" in f and "Nâng lên: many students" in f and ch[2][1] in f and "99" not in f and "undefined" not in f,f
    main_=lambda:pg.inner_text("main")
    async def di(k): await pg.click("#mo"); await pg.click(f"nav [data-k={k}]")
    for q in P:
      k=q["id"]; K=q["kieu"]; await di(k)
      if K!="nop": t=await main_(); assert "Yêu cầu" in t and q["yc0"][:25] in t and "Đạt khi" in t,(k,"thiếu yêu cầu trước khi làm"); assert not q.get("vm") or q["vm"] in t; assert not q.get("an") or q["de"] not in t and "Đề hiện ra khi" in t,(k,"đề lộ trước khi bắt đầu"); assert not await pg.evaluate("[...document.querySelectorAll('main .dethi')].some(e=>!e.textContent.trim())"),(k,"khung đề rỗng")
      if K in("khung","loi","lap","viet","tc"):
        await anh(k+"-0"); await pg.click("main [data-a=bd]"); t=await main_(); assert "Đạt khi" in t and (q.get("gon") or "Yêu cầu" in t and q["yc0"][:25] in t),(k,"thiếu yêu cầu lúc làm"); hd=await pg.evaluate("[...document.querySelectorAll('main textarea')].filter(e=>!e.labels.length).length"); assert hd==0 or K=="lap",(k,"ô không có nhãn"); g=[x for x in (q.get("huong") or {}) if x not in [a[0] for a in q.get("trich") or []]]; assert all([await pg.query_selector(f"#{k}-{x}-g") for x in g]),(k,"thiếu hướng dẫn tại ô")
      if K=="viet":
        await pg.fill(f"#{k}-bai","word "*260); assert q.get("thi") or "vượt" in await pg.inner_text(f"[data-dem=bai]"); await pg.fill(f"#{k}-bai","The fees was lower."); assert "vượt" not in await pg.inner_text(f"[data-dem=bai]"); await pg.fill(f"#{k}-bai","Short one. "+"word "*30+"end."); assert q.get("thi") or "Câu 2 dài 31 từ" in await pg.inner_text("[data-dem=bai]"); await pg.fill(f"#{k}-bai","The fees was lower.")
        if q["phut"][0]>1: await pg.click("[data-a=het]"); assert "Soát" in await pg.inner_text("#nhac") or "soát" in await pg.inner_text("#nhac"); assert await pg.is_editable(f"#{k}-bai"),"nộp sớm mà không nhắc soát"
        if q.get("sodo"):
          await pg.fill(f"#{k}-bai","One two three."); assert "Xuống dòng" in await pg.inner_text("[data-dem=bai]"); await pg.fill(f"#{k}-bai","One two three.\n\nFour five."); n=await pg.inner_text("[data-dem=bai]"); assert "Mở bài: 3 (cần 40–50), Thân bài 1: 2 (cần" in n and "Xuống dòng" not in n,n; await pg.fill(f"#{k}-bai","The fees was lower.")
          t=await main_(); assert "Mỗi đoạn viết gì" in t and ("Sửa lại." in t or "(dàn ý còn trống)" in t) and sum(a["phut"] for a in q["sodo"])==q["phut"][0]
        if q.get("moc"):
          assert not await pg.is_visible("#moc")
          for a,(m,loi) in enumerate(q["moc"]):
            await pg.clock.fast_forward(int((q["phut"][0]-m-([0]+[q["phut"][0]-x[0] for x in q["moc"]])[a])*60000)+(1000 if a==0 else 0)); await pg.clock.run_for(600); assert await pg.inner_text("#moc")==loi,(m,await pg.inner_text("#moc")); await pg.screenshot(path=f"{RA}/{k}-moc{m}.png")
        await pg.clock.fast_forward((q["phut"][0]+1)*60000); await pg.wait_for_selector(f"#{k}-bai[readonly]")
        for a,_ in q.get("trich") or []: await pg.fill(f"#{k}-{a}","cau vi du "+a)
        if q.get("nangSau"):
          for i in(0,2): await pg.click(f"[data-a=nang][data-k=z{i}]")
        if q["cham"] and q.get("thi"):
          for i,c in enumerate(q["cham"]): await pg.click(f'[data-a=cham][data-k=h{i}][data-v="{i%2}"]')
          assert all([await pg.input_value(f"#{k}-{a}")=="cau vi du "+a for a,_ in q.get("trich") or []])
        elif q["cham"]:
          nut=await pg.inner_text("[data-a=soat]"); assert all(c[0] in nut for c in q["cham"]),nut
          await pg.click("[data-a=soat]"); await pg.clock.run_for(100); await kiem_tc(k+"-bai",q["cham"])
          for i,c in enumerate(q["cham"]): await pg.click(f'[data-a=cham][data-k=h{i}][data-v="{"8" if len(c)==4 else "1"}"]')
        await anh(k+"-1")
      if K=="tc":
        await pg.click('[data-k=q0][data-v="1"]'); await pg.click("[data-a=het]"); n=await pg.inner_text("#nhac"); assert "Câu hỏi 2" in n and ("chưa viết lại" in n or "chưa viết ở Bước 2" in n),n
        for i,h in enumerate(q["hoi"]): await pg.click(f'[data-k=q{i}][data-v="{h["dung"]}"]')
        for v in q["viet"] or []: await pg.fill(f"#{k}-{v[0]}","This weight gain is serious.")
        await pg.clock.run_for(400); await pg.reload(); assert await pg.get_attribute(f'[data-k=q1][data-v="{q["hoi"][1]["dung"]}"]',"aria-pressed")=="true"
        await anh(k+"-1"); await pg.click("[data-a=het]"); h2=await pg.inner_text("main h2"); print(k,h2); assert h2==f"Đúng {len(q['hoi'])}/{len(q['hoi'])} câu"
        for i,c in enumerate(q["cham"] or []): await pg.click(f'[data-a=cham][data-k=h{i}][data-v="{i%2}"]')
        await anh(k+"-2")
      if K=="khung":
        o="#"+k+"-"+(q["o"][0][0] if q["o"] else "ov"); await pg.fill(o,"Overall x."); await pg.clock.run_for(400); await pg.reload(); assert await pg.input_value(o)=="Overall x."
        await pg.clock.fast_forward((q["phut"][0]+1)*60000); await pg.clock.run_for(600); assert await pg.is_editable(o) and (await pg.inner_text("#gio")).startswith("+"); await anh(k+"-1"); await pg.click("[data-a=het]")
        if q.get("sua"):
          n=await pg.inner_text("#nhac"); assert "Còn trống: "+q["o"][1][1].split(":")[0] in n,n; await pg.click("[data-a=het]"); assert await pg.is_editable(o),"dàn ý bị khóa"; await pg.fill(o,"Sửa lại.")
        await anh(k+"-2")
      if K=="loi":
        if q.get("gach"):
          assert all(c["u"] in c["c"] and not c.get("dung") for c in q["cau"]) and await pg.evaluate("document.querySelectorAll('main .gc').length")==len(q["cau"]) and not await pg.query_selector(f"#{k}-d0")
          await pg.click("[data-a=het]"); n=await pg.inner_text("#nhac"); assert "Câu 1, 2" in n and "tick" not in n,n
          for i,c in enumerate(q["cau"]): await pg.fill(f"#{k}-c{i}",c["d"][0])
          await anh(k+"-1"); await pg.click("[data-a=het]"); t=await pg.inner_text("main h2"); print(k,t); assert t==f"Đúng {len(q['cau'])}/{len(q['cau'])} câu"; await anh(k+"-2"); continue
        for i in range(len(q["cau"])): await pg.check(f"#{k}-d{i}")
        await pg.click("[data-a=het]"); n=await pg.inner_text("#nhac"); so=sum(1 for c in q["cau"] if c.get("dung")); assert f"đang tick {len(q['cau'])} câu" in n and f"chỉ có {so}." in n,n
        for i in range(len(q["cau"])): await pg.uncheck(f"#{k}-d{i}")
        i0=next(i for i,c in enumerate(q["cau"]) if not c.get("dung")); await pg.check(f"#{k}-d{i0}"); await pg.fill(f"#{k}-c{i0}",q["cau"][i0]["d"][0]); assert not await pg.is_checked(f"#{k}-d{i0}"),"sửa câu mà tick không tự bỏ"
        for i,c in enumerate(q["cau"]):
          if c.get("dung"): await pg.check(f"#{k}-d{i}")
          else: await pg.fill(f"#{k}-c{i}",c["d"][0])
        await anh(k+"-1"); await pg.click("[data-a=het]"); t=await pg.inner_text("main h2"); print(k,t); assert t==f"Đúng {len(q['cau'])}/{len(q['cau'])} câu"; await anh(k+"-2")
      if K=="the":
        for i in range(q["the"]): await pg.fill(f"#{k}-c{i}","The fees was high."); await pg.click(f'[data-a=mothe][data-k="{i}"]')
        await pg.click("[data-a=soat]"); await pg.clock.run_for(100); assert "1 chỗ cần sửa" in await pg.inner_text(f"#fb-{k}-the"); await anh(k+"-2")
      if K=="lap":
        await pg.fill(f"#{k}-v1","The fees was lower."); await pg.clock.fast_forward((q["phut"][0]+1)*60000); await pg.wait_for_selector("main [data-a=bd]"); await pg.click("main [data-a=bd]")
        z=[i for i,c in enumerate(q["cham"] or []) if len(c)==4] if q["trcc"] else []
        for i in z[:2]: await pg.click(f"[data-a=nang][data-k=z{i}]")
        await pg.evaluate("LOI_CODE='rate_limited'"); await pg.click("[data-a=soat]"); await pg.clock.run_for(100); assert "quá lượt" in await pg.inner_text(f"#fb-{k}-v1")
        await pg.evaluate("LOI_CODE=''"); await pg.click("[data-a=soat]"); await pg.clock.run_for(100); f=await pg.inner_text(f"#fb-{k}-v1"); assert "bịa" not in f and "1 chỗ" in f and await pg.evaluate(f"document.querySelectorAll('#fb-{k}-v1 img').length")==0
        if z: assert "already chosen to lift: "+", ".join(q["cham"][i][1] for i in z[:2]) in await pg.evaluate("HOI.at(-1)")
        for i in z[:2]: await pg.click(f"[data-a=nang][data-k=z{i}]")
        if q["cham"]: await kiem_tc(k+"-v1",q["cham"])
        await pg.click("[data-a=het]"); assert "Còn câu 1" in await pg.inner_text("#chuasoi"),"chưa soi mà vẫn sang vòng 2"; await pg.fill(f"#{k}-s0","The fees were lower."); await pg.fill("[data-k=w0]","fees số nhiều")
        if q["trcc"]:
          await pg.click("[data-k=r0][data-v='Ý chính']"); await pg.click("[data-a=het]"); n=await pg.inner_text("#nhac"); assert "chưa có câu nào là ví dụ" in n,n
          z=[i for i,c in enumerate(q["cham"]) if len(c)==4]
          if z:
            assert "Chưa chọn hai dòng" in n,n; assert "At most 3 errors" in await pg.evaluate("HOI.at(-1)")
            for i in z[:3]: await pg.click(f"[data-a=nang][data-k=z{i}]")
            await pg.click(f"[data-a=nang][data-k=z{z[2]}]"); assert await pg.evaluate("document.querySelectorAll('[data-a=nang][aria-pressed=true]').length")==2
        await anh(k+"-1"); await pg.click("[data-a=het]"); assert "fees was" not in await main_(); await pg.click("main [data-a=bd]")
        if q["trcc"] and any(len(c)==4 for c in q["cham"]): assert "Hai dòng cần nâng: "+", ".join(c[1] for c in [c for c in q["cham"] if len(c)==4][:2]) in await main_()
        if q.get("lan2"):
          t=await main_(); de2=q["lan2"]["de"].split("<br>")[0]; assert de2 in t and "Ý cho sẵn" in t and "Dàn ý của bạn" not in t and q["lan2"]["tu"] in t,t
        await pg.fill(f"#{k}-v2","The fees were lower."); await pg.click("[data-a=het]"); assert "Còn" in await pg.inner_text("#nhac"); await pg.click("[data-a=het]")
        for i,c in enumerate(q["cham"] or []): await pg.click(f'[data-a=cham][data-k=h{i}][data-v="{6+i%3 if len(c)==4 else i%2}"]')
        await anh(k+"-2")
    await pg.click("#bnop"); await pg.clock.run_for(100); bai=await pg.evaluate("G[0][1].bai"); assert "Đã nộp" in await pg.inner_text("#bao") and all(q["ten"] in bai for q in P if q["kieu"]!="nop"); assert "lap" not in [q["kieu"] for q in P] or "The fees was lower. → The fees were lower. | vì: fees số nhiều" in bai; assert "Thời gian làm thực tế: " in bai and "Bắt đầu: –" not in bai; await anh("nop"); assert not any(q["cham"] for q in P) or "Tự chấm:" in bai and ("[Claude chấm" in bai or not any(q["cham"] and not q.get("thi") and q["kieu"]!="tc" for q in P)); assert not any(q.get("trich") for q in P) or "cau vi du" in bai ; assert not any(q.get("lop") for q in P) or all(q["lop"][h["dung"]-1] in bai for q in P if q.get("lop") for h in q["hoi"]); assert not any(len(c)==4 for q in P for c in q["cham"] or []) or all(t in bai for t in ("Mức 8: ","Mức 7: ","Dưới 7: ")); assert not any(q["trcc"] for q in P) or "Vai trò từng câu vòng 1: 1 Ý chính" in bai and "Hai dòng chọn nâng: " in bai and "(chưa chọn)\nVòng 2" not in bai; assert not any(q.get("lan2") for q in P) or "Vòng 2, đề mới (" in bai; assert not any(q.get("nangSau") for q in P) or "Hai điểm chọn nâng ở bài sau: " in bai and "nâng ở bài sau: (chưa chọn)" not in bai; print(bai)
    open(RA+"/lenh.txt","w").write(await pg.evaluate("HOI.at(-1)||''"))
    for w in (360,820):
      m=await (await b.new_context(viewport={"width":w,"height":740},color_scheme="dark")).new_page(); await m.goto("file://"+F)
      for q in P:
        await m.click("#mo"); await m.click(f"nav [data-k={q['id']}]")
        if await m.query_selector("main [data-a=bd]"): await m.click("main [data-a=bd]")
        s=await m.evaluate("document.documentElement.scrollWidth"); assert s==w,(q["id"],s)
        await m.screenshot(path=f"{RA}/{w}-{q['id']}.png",full_page=True)
    print("LỖI:",er); assert not er; await b.close()
asyncio.run(main())
