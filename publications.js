(() => {
  const list = document.getElementById("publication-list");
  const controls = document.querySelector(".paper-filters");
  if (!list || !controls) return;

  const papers = Array.from(list.querySelectorAll(".paper"));
  const topicLinks = list.querySelectorAll(".topic-links a");
  const buttons = Array.from(controls.querySelectorAll("button[data-filter]"));

  function setFilter(filter) {
    for (const paper of papers) {
      paper.hidden = filter === "highlights" && !paper.classList.contains("highlighted");
    }
    for (const link of topicLinks) {
      const topic = document.getElementById(link.hash.slice(1));
      topic.hidden = !topic.querySelector(".paper:not([hidden])");
      link.hidden = topic.hidden;
    }
    for (const button of buttons) {
      button.setAttribute("aria-pressed", String(button.dataset.filter === filter));
    }
  }

  for (const button of buttons) {
    const count = button.dataset.filter === "all" ? papers.length : list.querySelectorAll(".highlighted").length;
    button.textContent += " (" + count + ")";
    button.addEventListener("click", () => setFilter(button.dataset.filter));
  }
  controls.hidden = false;

  function revealLinkedPaper() {
    const target = document.getElementById(location.hash.slice(1));
    if (target?.matches(".paper[hidden], .paper-topic[hidden]")) {
      setFilter("all");
      target.scrollIntoView();
    }
  }

  window.addEventListener("hashchange", revealLinkedPaper);
  document.addEventListener("click", event => {
    const link = event.target.closest('a[href^="#"]');
    if (link?.hash === location.hash) revealLinkedPaper();
  });
})();
