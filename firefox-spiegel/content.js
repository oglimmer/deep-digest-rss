// Logs in with CREDENTIALS (from credentials.js) when the /spiegel page shows the login form.
// shortcut: fills the SPA's form by element id, breaks if LoginForm.vue renames #login-email / #login-password.
const fill = (el, value) => {
  el.value = value
  el.dispatchEvent(new Event('input', { bubbles: true })) // Vue v-model listens to input
}

const tryLogin = () => {
  const email = document.getElementById('login-email')
  const password = document.getElementById('login-password')
  if (!email || !password) return false
  fill(email, CREDENTIALS.email)
  fill(password, CREDENTIALS.password)
  email.form.requestSubmit()
  return true
}

if (!tryLogin()) {
  const observer = new MutationObserver(() => tryLogin() && observer.disconnect())
  observer.observe(document.documentElement, { childList: true, subtree: true })
  setTimeout(() => observer.disconnect(), 10000)
}
