"use strict";
const byId = id => document.getElementById(id);
const statusLine = byId("status");
let token = "";
let conversation = null;
let session = new AbortController();

function signOut() {
  session.abort();
  session = new AbortController();
  token = "";
  conversation = null;
  for (const id of ["messages", "loans", "tickets"]) byId(id).replaceChildren();
  byId("welcome").textContent = "My account";
  byId("chat").reset();
  byId("dashboard").hidden = byId("logout").hidden = true;
  byId("signin").hidden = false;
  statusLine.textContent = "";
}

async function api(path, data) {
  const headers = {};
  if (token) headers.Authorization = "Bearer " + token;
  if (data) headers["Content-Type"] = "application/json";
  const response = await fetch("/api/" + path, {
    method: data ? "POST" : "GET", headers, body: JSON.stringify(data), signal: session.signal
  });
  const result = await response.json();
  if (!response.ok) {
    if (response.status === 401 && token) signOut();
    throw new Error(result.detail || "Request failed. Please try again.");
  }
  return result;
}

function card(parent, heading, description) {
  const row = document.createElement("article");
  const title = document.createElement("strong");
  const text = document.createElement("p");
  title.textContent = heading;
  text.textContent = description;
  row.append(title, text);
  parent.append(row);
}

async function showTickets() {
  const rows = await api("tickets");
  const list = byId("tickets");
  list.replaceChildren();
  if (!rows.length) list.textContent = "You have no support tickets.";
  for (const row of rows) card(list, row.subject, row.status + " · " + row.id);
}

byId("logout").onclick = signOut;
byId("login").onsubmit = async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const button = form.querySelector("button");
  button.disabled = true;
  statusLine.textContent = "Signing in…";
  try {
    token = (await api("auth/login", Object.fromEntries(new FormData(form)))).access_token;
    const [profile, loans] = await Promise.all([api("auth/me"), api("loans"), showTickets()]);
    byId("welcome").textContent = "Welcome, " + profile.name;
    const inr = new Intl.NumberFormat("en-IN", {style: "currency", currency: "INR"});
    byId("loans").replaceChildren();
    if (!loans.length) byId("loans").textContent = "You have no loans.";
    for (const loan of loans) {
      card(byId("loans"), loan.loan_type + " · " + loan.id,
        loan.status + "\nOutstanding balance " + inr.format(loan.outstanding_amount));
    }
    form.reset();
    byId("signin").hidden = true;
    byId("dashboard").hidden = byId("logout").hidden = false;
    statusLine.textContent = "";
  } catch (error) {
    signOut();
    statusLine.textContent = error.message;
  } finally { button.disabled = false; }
};

byId("chat").onsubmit = async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const field = form.elements.message;
  const message = field.value.trim();
  if (!message) return;
  const button = form.querySelector("button");
  field.disabled = button.disabled = true;
  statusLine.textContent = "LoanAssist is working on your request…";
  try {
    const result = await api("chat", {message, conversation_id: conversation});
    conversation = result.conversation_id;
    const log = byId("messages");
    card(log, "You", message);
    card(log, "LoanAssist", result.response);
    log.scrollTop = log.scrollHeight;
    field.value = "";
    statusLine.textContent = "";
    if (result.escalated) await showTickets();
  } catch (error) {
    if (error.name !== "AbortError") statusLine.textContent = error.message;
  } finally { field.disabled = button.disabled = false; }
};
