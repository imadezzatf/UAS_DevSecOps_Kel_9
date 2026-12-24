Vue.createApp({
  data: () => ({ isNew: false, creating: false, selected: null, token: sessionStorage.getItem("token"), username: "", password: "", user: {}, stats: {}, tickets: [], q: "", filter: "", replies: {}, draft: { title: "", description: "", category: "jaringan", priority: "sedang" }, labels: { open: "Baru", progress: "Diproses", done: "Selesai" }, error: "" }),
  mounted() { if (this.token) this.load(); },
  computed: { current() { return this.tickets.find(t => t.id === this.selected); } },
  methods: {
    date(v) { return new Date(v).toLocaleString("id-ID", { dateStyle: "medium", timeStyle: "short" }); },
    async api(url, method = "GET", body) {
      this.error = "";
      const headers = { "Content-Type": "application/json" };
      if (this.token) headers.Authorization = "Bearer " + this.token;
      const r = await fetch(url, { method, headers, body: body && JSON.stringify(body) });
      if (r.status === 401 && this.token) this.logout();
      const data = r.status === 204 ? null : await r.json();
      if (!r.ok) { this.error = Object.values(data).flat().join(" "); throw new Error(this.error); }
      return data;
    },
    async login() {
      const d = await this.api("/api/login", "POST", { username: this.username, password: this.password });
      this.token = d.access; sessionStorage.setItem("token", d.access); this.password = ""; await this.load();
    },
    async register() {
      await this.api("/api/register", "POST", { username: this.username, password: this.password });
      await this.login();
    },
    logout() { sessionStorage.removeItem("token"); this.token = null; this.tickets = []; this.user = {}; this.selected = null; this.creating = false; },
    async load() {
      this.user = await this.api("/api/me");
      this.stats = await this.api("/api/stats");
      this.tickets = await this.api("/api/tickets/?" + new URLSearchParams({ q: this.q, status: this.filter }));
    },
    async add() { await this.api("/api/tickets/", "POST", this.draft); this.draft.title = this.draft.description = ""; this.creating = false; await this.load(); },
    async setStatus(t, status) { await this.api(`/api/tickets/${t.id}/`, "PATCH", { status }); await this.load(); },
    async comment(t) { await this.api(`/api/tickets/${t.id}/comment/`, "POST", { body: this.replies[t.id] }); this.replies[t.id] = ""; await this.load(); }
  }
}).mount("#app");
