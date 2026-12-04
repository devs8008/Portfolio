(function () {
    // 1. Mobile navigation toggle
    const navToggle = document.getElementById("nav-toggle");
    const primaryNav = document.getElementById("primary-nav");
    if (navToggle && primaryNav) {
        const setOpen = (open) => {
            primaryNav.classList.toggle("is-open", open);
            navToggle.setAttribute("aria-expanded", String(open));
        };

        navToggle.addEventListener("click", () => {
            setOpen(!primaryNav.classList.contains("is-open"));
        });

        primaryNav.querySelectorAll("a").forEach((link) => {
            link.addEventListener("click", () => setOpen(false));
        });

        document.addEventListener("keydown", (e) => {
            if (e.key === "Escape" && primaryNav.classList.contains("is-open")) {
                setOpen(false);
                navToggle.focus();
            }
        });
    }

    // 2. Interactive Python print() console
    const term = document.getElementById("terminal");
    const body = document.getElementById("term-body");
    const historyEl = document.getElementById("term-history");
    const form = document.getElementById("term-form");
    const input = document.getElementById("term-input");

    if (term && body && historyEl && form && input) {
        const cmdHistory = [];
        let historyIdx = -1;

        function parsePrint(raw) {
            const match = raw.match(/^print\s*\(([\s\S]*)\)$/);
            if (!match) {
                return { ok: false, error: 'Only basic Python print("...") statements are supported (or "clear").' };
            }
            const inner = match[1];
            let i = 0;
            const args = [];
            const skipWs = () => {
                while (i < inner.length && /\s/.test(inner[i])) i++;
            };

            skipWs();
            if (i === inner.length) {
                return { ok: true, output: "" };
            }

            while (i < inner.length) {
                skipWs();
                if (i >= inner.length) break;

                const ch = inner[i];
                if (ch === '"' || ch === "'") {
                    const quote = ch;
                    i++;
                    let str = "";
                    let closed = false;
                    while (i < inner.length) {
                        const c = inner[i++];
                        if (c === "\\") {
                            if (i >= inner.length) {
                                return { ok: false, error: "SyntaxError: unterminated string literal" };
                            }
                            const esc = inner[i++];
                            if (esc === "n") str += "\n";
                            else if (esc === "t") str += "\t";
                            else str += esc;
                        } else if (c === quote) {
                            closed = true;
                            break;
                        } else {
                            str += c;
                        }
                    }
                    if (!closed) {
                        return { ok: false, error: "SyntaxError: unterminated string literal" };
                    }
                    args.push(str);
                } else {
                    const start = i;
                    while (i < inner.length && inner[i] !== ",") i++;
                    const token = inner.slice(start, i).trim();
                    if (!token) {
                        return { ok: false, error: "SyntaxError: invalid syntax" };
                    }
                    if (/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$/.test(token) || token === "True" || token === "False" || token === "None") {
                        args.push(token);
                    } else if (/^[A-Za-z_][A-Za-z0-9_]*$/.test(token)) {
                        return { ok: false, error: `NameError: name '${token}' is not defined` };
                    } else {
                        return { ok: false, error: 'SyntaxError: try print("hello")' };
                    }
                }

                skipWs();
                if (i < inner.length) {
                    if (inner[i] === ",") {
                        i++;
                    } else {
                        return { ok: false, error: "SyntaxError: invalid syntax" };
                    }
                }
            }

            return { ok: true, output: args.join(" ") };
        }

        function appendLine(text, className) {
            const div = document.createElement("div");
            if (className) div.className = className;
            div.textContent = text === "" ? "\u00a0" : text;
            historyEl.appendChild(div);
        }

        term.addEventListener("click", () => {
            if (!window.getSelection().toString()) {
                input.focus();
            }
        });

        input.addEventListener("keydown", (e) => {
            if (e.key === "ArrowUp") {
                if (!cmdHistory.length) return;
                e.preventDefault();
                historyIdx = historyIdx <= 0 ? 0 : historyIdx - 1;
                input.value = cmdHistory[historyIdx];
            } else if (e.key === "ArrowDown") {
                if (!cmdHistory.length) return;
                e.preventDefault();
                if (historyIdx >= cmdHistory.length - 1) {
                    historyIdx = cmdHistory.length;
                    input.value = "";
                } else {
                    historyIdx++;
                    input.value = cmdHistory[historyIdx];
                }
            }
        });

        form.addEventListener("submit", (e) => {
            e.preventDefault();
            const raw = input.value;
            const trimmed = raw.trim();
            input.value = "";
            if (!trimmed) return;

            cmdHistory.push(raw);
            historyIdx = cmdHistory.length;

            if (trimmed === "clear" || trimmed === "cls") {
                historyEl.textContent = "";
                return;
            }

            appendLine(">>> " + raw, "console-accent");
            const result = parsePrint(trimmed);
            appendLine(result.ok ? result.output : result.error, result.ok ? "term-out" : "term-err");
            body.scrollTop = body.scrollHeight;
        });
    }

    // 3. Contact form async submission with validation
    const contactForm = document.getElementById("contact-form");
    const contactSubmit = document.getElementById("contact-submit");
    const contactStatus = document.getElementById("contact-status");

    if (contactForm && contactSubmit && contactStatus) {
        const fields = ["name", "email", "subject", "message"];
        const setFieldError = (name, message) => {
            const el = contactForm.querySelector(`[name="${name}"]`);
            const errEl = document.getElementById(`error-${name}`);
            if (el) {
                el.setAttribute("aria-invalid", message ? "true" : "false");
            }
            if (errEl) {
                errEl.textContent = message || "";
            }
        };

        fields.forEach((name) => {
            const el = contactForm.querySelector(`[name="${name}"]`);
            if (!el) return;
            el.addEventListener("input", () => {
                if (el.getAttribute("aria-invalid") === "true" && el.value.trim()) {
                    setFieldError(name, "");
                }
            });
        });

        contactForm.addEventListener("submit", (e) => {
            e.preventDefault();
            let valid = true;
            fields.forEach((name) => {
                const el = contactForm.querySelector(`[name="${name}"]`);
                if (!el) return;
                if (!el.checkValidity()) {
                    valid = false;
                    setFieldError(name, el.validationMessage || "This field is required.");
                } else {
                    setFieldError(name, "");
                }
            });
            if (!valid) {
                contactStatus.textContent = "Please complete the highlighted fields.";
                contactStatus.classList.add("is-error");
                return;
            }

            contactSubmit.disabled = true;
            contactSubmit.setAttribute("aria-busy", "true");
            contactStatus.classList.remove("is-error");
            contactStatus.textContent = "Sending message...";

            fetch(contactForm.action, {
                method: "POST",
                body: new FormData(contactForm),
                headers: { "X-Requested-With": "XMLHttpRequest" },
            })
                .then(async (resp) => {
                    const data = await resp.json();
                    if (!resp.ok || !data.ok) {
                        const errors = data.errors || {};
                        fields.forEach((name) => {
                            if (errors[name] && errors[name].length) {
                                setFieldError(name, errors[name][0]);
                            }
                        });
                        contactStatus.textContent = "Please review the fields above and try again.";
                        contactStatus.classList.add("is-error");
                        return;
                    }
                    contactForm.reset();
                    contactStatus.classList.remove("is-error");
                    contactStatus.textContent = data.message || "Message received.";
                })
                .catch(() => {
                    contactStatus.textContent = "Unable to submit right now. Please email directly.";
                    contactStatus.classList.add("is-error");
                })
                .finally(() => {
                    contactSubmit.disabled = false;
                    contactSubmit.removeAttribute("aria-busy");
                });
        });
    }

    // 4. Subtle section/card reveal
    const revealEls = document.querySelectorAll("[data-reveal]");
    if (revealEls.length && "IntersectionObserver" in window) {
        const observer = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add("is-in");
                        observer.unobserve(entry.target);
                    }
                });
            },
            { rootMargin: "0px 0px -8% 0px" }
        );
        revealEls.forEach((el) => observer.observe(el));
    } else {
        revealEls.forEach((el) => el.classList.add("is-in"));
    }
})();
