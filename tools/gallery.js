"use strict";

const dialog = document.querySelector("dialog");
const cards = [...document.querySelectorAll(".card")];
const closeButton = document.querySelector("#close");
const turnButton = document.querySelector("#turn");
let current = 0;
let turned = false;

function displayCard(index) {
  current = (index + cards.length) % cards.length;
  const card = cards[current];
  turned = false;
  turnButton.hidden = !card.dataset.turn;
  turnButton.textContent = "Turn head";
  dialog.classList.toggle("icon", Boolean(card.closest(".icons")));
  document.querySelector("#image").src = card.href;
  document.querySelector("#image-title").textContent = card.dataset.title;
  document.querySelector("#image-note").textContent = card.dataset.note;
  const sample = {"kit-at-the-door": 99, "kit-mismatched-mugs": 99, "val-speaks": 106, "val-changing-shoes": 106}[card.id];
  const play = document.querySelector("#play-scene");
  play.hidden = !sample;
  if (sample) play.href = "../?chapter=day" + sample;
}

if (dialog.showModal) {
  for (const [index, card] of cards.entries()) {
    card.addEventListener("click", event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      displayCard(index);
      dialog.showModal();
      closeButton.focus();
    });
  }
  closeButton.addEventListener("click", () => dialog.close());
  turnButton.addEventListener("click", () => {
    const card = cards[current];
    turned = !turned;
    document.querySelector("#image").src = turned ? card.dataset.turn : card.href;
    document.querySelector("#image-note").textContent = turned ? card.dataset.turnNote : card.dataset.note;
    turnButton.textContent = turned ? "First pose" : "Turn head";
  });
  document.querySelector("#prev").addEventListener("click", () => displayCard(current - 1));
  document.querySelector("#next").addEventListener("click", () => displayCard(current + 1));
  dialog.addEventListener("keydown", event => {
    if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
      event.preventDefault();
      displayCard(current + (event.key === "ArrowLeft" ? -1 : 1));
    }
  });
  dialog.addEventListener("close", () => cards[current].focus());
  const linked = cards.findIndex(card => "#" + card.id === window.location.hash);
  if (linked !== -1) {
    displayCard(linked);
    dialog.showModal();
    closeButton.focus();
  }
}
