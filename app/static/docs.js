const toc = document.getElementById("toc");
const headings = [...document.querySelectorAll("#doc h2[id]")];
headings.forEach((heading) => {
  const link = document.createElement("a");
  link.href = `#${heading.id}`;
  link.textContent = heading.textContent.replace(/^\d+/, "").trim();
  toc.append(link);
});
const tocLinks = [...toc.querySelectorAll("a")];
function markActive() {
  let current = headings[0];
  for (const heading of headings) {
    if (heading.getBoundingClientRect().top < 120) current = heading;
  }
  tocLinks.forEach((link) => link.classList.toggle("active", current && link.hash === `#${current.id}`));
}
document.addEventListener("scroll", markActive, { passive: true });
markActive();
