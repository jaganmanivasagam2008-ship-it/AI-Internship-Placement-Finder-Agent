(function () {
  "use strict";

  const opportunities = [
    {id:1,company:"DemoTech Labs",title:"Python Developer Intern",skills:"Python, SQL, Flask, Git",location:"Bengaluru",pay:"₹15,000/month",type:"Internship",experience:"Fresher",deadline:"2027-03-31",description:"Build small Python web features with mentor support."},
    {id:2,company:"CampusCloud Demo",title:"Web Developer Intern",skills:"HTML, CSS, JavaScript, Git",location:"Remote",pay:"₹12,000/month",type:"Internship",experience:"Fresher",deadline:"2027-04-15",description:"Create accessible web pages and test them on mobile."},
    {id:3,company:"Sample Analytics Co.",title:"Data Analyst Intern",skills:"Python, SQL, Excel, Data Visualization",location:"Hyderabad",pay:"₹18,000/month",type:"Internship",experience:"Fresher",deadline:"2027-04-20",description:"Explore sample datasets and prepare reports."},
    {id:4,company:"CodeBridge Demo",title:"Java Developer Intern",skills:"Java, OOP, SQL, Git",location:"Pune",pay:"₹16,000/month",type:"Internship",experience:"Fresher",deadline:"2027-05-01",description:"Assist with beginner-friendly Java service tasks."},
    {id:5,company:"FutureML Demo",title:"AI/ML Intern",skills:"Python, Machine Learning, Pandas, NumPy",location:"Remote",pay:"₹20,000/month",type:"Internship",experience:"0-1 years",deadline:"2027-05-10",description:"Experiment with supervised learning on public datasets."},
    {id:6,company:"Northstar Demo Systems",title:"Software Engineer Trainee",skills:"Java, Python, Data Structures, SQL",location:"Chennai",pay:"₹4.2 LPA",type:"Full-time Job",experience:"Fresher",deadline:"2027-05-15",description:"Entry-level training role for graduating students."},
    {id:7,company:"PixelPath Demo",title:"Frontend Developer",skills:"HTML, CSS, JavaScript, React",location:"Mumbai",pay:"₹5.0 LPA",type:"Full-time Job",experience:"0-1 years",deadline:"2027-05-20",description:"Develop responsive interfaces with a product team."},
    {id:8,company:"ServerSpring Demo",title:"Backend Developer",skills:"Python, Flask, REST APIs, SQL",location:"Delhi",pay:"₹5.5 LPA",type:"Full-time Job",experience:"0-1 years",deadline:"2027-05-25",description:"Help maintain APIs and write clear technical notes."},
    {id:9,company:"BuildTogether Demo",title:"Full-Stack Developer Intern",skills:"JavaScript, React, Node.js, SQL",location:"Remote",pay:"₹18,000/month",type:"Internship",experience:"Fresher",deadline:"2027-06-01",description:"Contribute to a supervised learning project."},
    {id:10,company:"Greenfield Demo Group",title:"Graduate Trainee",skills:"Communication, Excel, Python, SQL",location:"Kochi",pay:"₹3.8 LPA",type:"Full-time Job",experience:"Fresher",deadline:"2027-06-05",description:"Rotational graduate programme with technical onboarding."},
    {id:11,company:"BrightByte Demo",title:"QA Automation Intern",skills:"Python, Selenium, Git, Testing",location:"Jaipur",pay:"₹14,000/month",type:"Internship",experience:"Fresher",deadline:"2027-06-10",description:"Write and maintain automated checks for demo software."},
    {id:12,company:"OpenTrail Demo",title:"Cloud Support Intern",skills:"Linux, Networking, Python, AWS",location:"Remote",pay:"₹17,000/month",type:"Internship",experience:"0-1 years",deadline:"2027-06-15",description:"Learn cloud operations in a supervised sandbox."},
    {id:13,company:"TableWise Demo",title:"Database Intern",skills:"SQL, PostgreSQL, Python, Data Modeling",location:"Ahmedabad",pay:"₹15,000/month",type:"Internship",experience:"Fresher",deadline:"2027-06-20",description:"Practice queries and documentation using sample data."},
    {id:14,company:"SecureSteps Demo",title:"Cybersecurity Trainee",skills:"Linux, Networking, Python, Security Basics",location:"Noida",pay:"₹4.0 LPA",type:"Full-time Job",experience:"Fresher",deadline:"2027-06-25",description:"Assist with defensive security checklists and reporting."},
    {id:15,company:"DesignLoop Demo",title:"UI Developer Intern",skills:"HTML, CSS, JavaScript, Figma",location:"Indore",pay:"₹13,000/month",type:"Internship",experience:"Fresher",deadline:"2027-06-30",description:"Turn sample designs into accessible responsive pages."}
  ];
  const keys = {profile:"placementpath.profile.v1",saved:"placementpath.saved.v1",apps:"placementpath.apps.v1"};
  const statuses = ["Interested","Applied","Interview","Selected","Rejected"];
  const $ = (selector) => document.querySelector(selector);
  const escapeHtml = (value) => String(value == null ? "" : value).replace(/[&<>"']/g, (char) => ({
    "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"
  }[char]));
  const read = (key, fallback) => {
    try { return JSON.parse(localStorage.getItem(key)) || fallback; }
    catch (_error) { return fallback; }
  };
  const write = (key, value) => localStorage.setItem(key, JSON.stringify(value));
  let profile = read(keys.profile, {});
  let saved = read(keys.saved, []);
  let applications = read(keys.apps, []);
  let toastTimer;

  function notify(message) {
    const toast = $("#toast");
    toast.textContent = message;
    toast.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove("show"), 2600);
  }

  function skills(value) {
    return new Set(String(value || "").split(/[,;\n]/).map((part) => part.trim().toLowerCase()).filter(Boolean));
  }

  function score(item) {
    const studentSkills = skills(profile.skills);
    const required = item.skills.split(",").map((part) => part.trim());
    const matches = required.filter((skill) => studentSkills.has(skill.toLowerCase()));
    const missing = required.filter((skill) => !studentSkills.has(skill.toLowerCase()));
    let points = required.length ? (matches.length / required.length) * 70 : 0;
    const role = String(profile.preferred_role || "").trim().toLowerCase();
    const roleMatches = Boolean(role && (item.title.toLowerCase().includes(role) || role.includes(item.title.toLowerCase())));
    if (roleMatches) points += 15;
    const location = String(profile.preferred_location || "").trim().toLowerCase();
    const locationMatches = Boolean(location && (item.location.toLowerCase().includes(location) || location.includes(item.location.toLowerCase())));
    if (locationMatches) points += 10;
    else if (location && item.location.toLowerCase() === "remote") points += 5;
    const type = profile.preferred_type || "Both";
    if (type === "Both" || type === item.type) points += 5;
    else points -= 10;
    const reason = [];
    if (matches.length) reason.push("Your " + matches.join(", ") + " skills match this opportunity.");
    else reason.push("This opportunity may help you build relevant skills.");
    if (roleMatches) reason.push("The role aligns with your preferred job role.");
    if (locationMatches) reason.push("The location matches your preference.");
    else if (location && item.location.toLowerCase() === "remote") reason.push("This remote opportunity is accessible from your preferred location.");
    if (missing.length) reason.push("Learning " + missing.join(", ") + " could improve your suitability.");
    return {score:Math.max(0,Math.min(100,Math.round(points))),matches,missing,reason:reason.join(" ")};
  }

  function card(item, actions) {
    const result = score(item);
    const isSaved = saved.includes(item.id);
    const hasApplication = applications.some((application) => application.id === item.id);
    return `<article class="card">
      <div class="company"><span class="avatar">${escapeHtml(item.company.charAt(0).toUpperCase())}</span>
        <div class="company-name"><strong>${escapeHtml(item.company)}</strong><span>${escapeHtml(item.location)}</span></div>
        <span class="match">${result.score}% match</span>
      </div>
      <h3>${escapeHtml(item.title)}</h3>
      <div class="tags"><span class="tag type">${escapeHtml(item.type)}</span><span class="tag">${escapeHtml(item.experience)}</span></div>
      <p class="skills"><strong>Skills:</strong> ${escapeHtml(item.skills)}</p>
      <div class="details"><span>Stipend / salary</span><strong>${escapeHtml(item.pay)}</strong></div>
      <div class="details"><span>Apply by</span><strong>${escapeHtml(item.deadline)}</strong></div>
      <p class="description">${escapeHtml(item.description)}</p>
      <p class="reason">${escapeHtml(result.reason)}</p>
      ${result.missing.length ? `<p class="missing"><strong>Skills to explore:</strong> ${escapeHtml(result.missing.join(", "))}</p>` : ""}
      <span class="demo-label">DEMO LISTING · NOT A VERIFIED VACANCY</span>
      <div class="card-actions">
        ${actions ? `<button class="button primary" data-action="apply" data-id="${item.id}">${hasApplication ? "Update tracker" : "Track application"}</button>
        <button class="button secondary" data-action="save" data-id="${item.id}">${isSaved ? "♥ Saved" : "♡ Save"}</button>` : ""}
        <a class="button secondary" href="https://example.com/demo-application" target="_blank" rel="noopener noreferrer">Apply Now ↗</a>
      </div>
    </article>`;
  }

  function empty(message, description, view) {
    return `<div class="empty"><h3>${escapeHtml(message)}</h3><p>${escapeHtml(description)}</p>${view ? `<button class="button secondary" data-go="${view}">Explore opportunities</button>` : ""}</div>`;
  }

  function ranked() {
    return opportunities.map((item) => ({item,result:score(item)}))
      .sort((a,b) => b.result.score - a.result.score || a.item.deadline.localeCompare(b.item.deadline));
  }

  function renderDashboard() {
    const sorted = ranked();
    $("#welcome-title").textContent = profile.name ? "Welcome, " + profile.name : "Find an opportunity that fits you";
    $("#recommended-count").textContent = profile.skills ? String(Math.min(3, sorted.length)) : "—";
    $("#saved-count").textContent = String(saved.length);
    $("#saved-nav-count").textContent = String(saved.length);
    $("#recommended-list").innerHTML = profile.skills
      ? sorted.slice(0,3).map(({item}) => card(item,true)).join("")
      : empty("Set up your profile to get recommendations","Add your skills and preferences to see estimated matches.","profile");
    $("#recent-list").innerHTML = [...opportunities].sort((a,b) => b.id-a.id).slice(0,3).map((item) => card(item,true)).join("");
  }

  function renderOpportunities() {
    const query = $("#filter-query").value.trim().toLowerCase();
    const skill = $("#filter-skill").value.trim().toLowerCase();
    const location = $("#filter-location").value.trim().toLowerCase();
    const company = $("#filter-company").value.trim().toLowerCase();
    const type = $("#filter-type").value;
    const experience = $("#filter-experience").value;
    let results = opportunities.filter((item) => {
      const searchable = [item.title,item.company,item.location,item.skills].join(" ").toLowerCase();
      return (!query || searchable.includes(query)) &&
        (!skill || item.skills.toLowerCase().includes(skill)) &&
        (!location || item.location.toLowerCase().includes(location)) &&
        (!company || item.company.toLowerCase().includes(company)) &&
        (!type || item.type === type) &&
        (!experience || item.experience.toLowerCase().includes(experience.toLowerCase()));
    });
    results = results.map((item) => ({item,result:score(item)}))
      .sort((a,b) => b.result.score-a.result.score || a.item.deadline.localeCompare(b.item.deadline));
    $("#result-count").textContent = results.length + " result" + (results.length === 1 ? "" : "s");
    $("#opportunity-list").innerHTML = results.length
      ? results.map(({item}) => card(item,true)).join("")
      : empty("No opportunities match those filters","Try a broader keyword or clear the filters.");
  }

  function renderSaved() {
    const items = opportunities.filter((item) => saved.includes(item.id));
    $("#saved-list").innerHTML = items.length
      ? items.map((item) => card(item,true)).join("")
      : empty("Your saved list is empty","Save an opportunity and it will appear here.","opportunities");
  }

  function renderApplications() {
    if (!applications.length) {
      $("#application-list").innerHTML = empty("Your tracker is ready","Choose “Track application” on a role to add it here.","opportunities");
      return;
    }
    $("#application-list").innerHTML = `<div class="table-wrap"><table class="table"><thead><tr><th>Opportunity</th><th>Company</th><th>Type</th><th>Status</th><th>Deadline</th></tr></thead><tbody>
      ${applications.map((application) => {
        const item = opportunities.find((opportunity) => opportunity.id === application.id);
        if (!item) return "";
        return `<tr><td><strong>${escapeHtml(item.title)}</strong><div class="demo-label">Demo listing</div></td><td>${escapeHtml(item.company)}</td><td>${escapeHtml(item.type)}</td><td><select data-status="${item.id}" aria-label="Status for ${escapeHtml(item.title)}">${statuses.map((status) => `<option ${application.status === status ? "selected" : ""}>${status}</option>`).join("")}</select></td><td>${escapeHtml(item.deadline)}</td></tr>`;
      }).join("")}
    </tbody></table></div>`;
  }

  function renderAll() {
    renderDashboard();
    renderOpportunities();
    renderSaved();
    renderApplications();
  }

  function showView(name) {
    document.querySelectorAll(".view").forEach((section) => section.classList.toggle("active", section.id === "view-" + name));
    document.querySelectorAll(".nav-link").forEach((button) => button.classList.toggle("active", button.dataset.view === name));
    $("#nav").classList.remove("open");
    $("#menu-toggle").setAttribute("aria-expanded","false");
    window.scrollTo({top:0,behavior:"smooth"});
  }

  function fillProfile() {
    Object.entries(profile).forEach(([name,value]) => {
      const field = document.querySelector(`[name="${name}"]`);
      if (field && value) field.value = value;
    });
  }

  document.addEventListener("click", (event) => {
    const viewButton = event.target.closest("[data-view]");
    if (viewButton) { showView(viewButton.dataset.view); return; }
    const goButton = event.target.closest("[data-go]");
    if (goButton) { showView(goButton.dataset.go); return; }
    const action = event.target.closest("[data-action]");
    if (!action) return;
    const id = Number(action.dataset.id);
    if (action.dataset.action === "save") {
      saved = saved.includes(id) ? saved.filter((value) => value !== id) : [...saved,id];
      write(keys.saved,saved);
      notify(saved.includes(id) ? "Opportunity saved in this browser." : "Removed from saved opportunities.");
    } else if (action.dataset.action === "apply") {
      const existing = applications.find((item) => item.id === id);
      if (existing) existing.status = "Applied";
      else applications.push({id,status:"Applied"});
      write(keys.apps,applications);
      notify("Added to your application tracker.");
    }
    renderAll();
  });

  $("#profile-form").addEventListener("submit", (event) => {
    event.preventDefault();
    profile = Object.fromEntries(new FormData(event.currentTarget).entries());
    write(keys.profile,profile);
    renderAll();
    notify("Profile saved in this browser. Recommendations updated.");
  });

  $("#clear-profile").addEventListener("click", () => {
    if (!window.confirm("Clear the profile saved in this browser?")) return;
    localStorage.removeItem(keys.profile);
    profile = {};
    $("#profile-form").reset();
    renderAll();
    notify("Browser profile cleared.");
  });

  $("#filters").addEventListener("submit", (event) => { event.preventDefault(); renderOpportunities(); });
  $("#filters").addEventListener("input", renderOpportunities);
  $("#filters").addEventListener("change", renderOpportunities);
  $("#clear-filters").addEventListener("click", () => { $("#filters").reset(); renderOpportunities(); });

  $("#hero-search").addEventListener("submit", (event) => {
    event.preventDefault();
    $("#filter-query").value = $("#hero-query").value;
    showView("opportunities");
    renderOpportunities();
  });

  $("#application-list").addEventListener("change", (event) => {
    const select = event.target.closest("[data-status]");
    if (!select) return;
    const application = applications.find((item) => item.id === Number(select.dataset.status));
    if (application) {
      application.status = select.value;
      write(keys.apps,applications);
      notify("Application status updated.");
      renderApplications();
    }
  });

  $("#menu-toggle").addEventListener("click", () => {
    const open = $("#nav").classList.toggle("open");
    $("#menu-toggle").setAttribute("aria-expanded",String(open));
  });

  fillProfile();
  renderAll();
})();
