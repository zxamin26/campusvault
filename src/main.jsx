import React, { useEffect, useMemo, useState } from 'react'
import { createRoot } from 'react-dom/client'
import './style.css'

const sampleProjects = [
  {
    id: 1,
    title: 'Digital examination system',
    description: 'Develop backend services for examination workflows and secure assessment delivery.',
    requirements: 'Python · FastAPI · PostgreSQL',
    semester: 3,
    deadline: '2026-12-20',
    faculty_id: 1
  },
  {
    id: 2,
    title: 'Attendance module',
    description: 'Prototype a reliable attendance workflow and reporting interface.',
    requirements: 'Python · REST APIs',
    semester: 1,
    deadline: '2026-12-22',
    faculty_id: 1
  },
  {
    id: 3,
    title: 'Academic resource index',
    description: 'Organise departmental learning materials into a searchable catalogue.',
    requirements: 'SQL · Python',
    semester: 2,
    deadline: '2026-12-28',
    faculty_id: 2
  }
]

const formatDate = value => value
  ? new Date(value.length === 10 ? `${value}T00:00:00` : value)
      .toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' })
  : '—'

function Status({ value }) {
  const status = value || 'unknown'
  return <span className={`status ${status}`}>{status}</span>
}

function tokenSubject(token) {
  try {
    const encoded = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')
    const payload = JSON.parse(atob(encoded.padEnd(Math.ceil(encoded.length / 4) * 4, '=')))
    return Number(payload.sub)
  } catch {
    return null
  }
}

function App() {
  const [session, setSession] = useState(null)
  const [page, setPage] = useState('register')
  const [projects, setProjects] = useState([])
  const [applications, setApplications] = useState([])
  const [applicants, setApplicants] = useState([])
  const [facultyQueue, setFacultyQueue] = useState([])
  const [selectedProject, setSelectedProject] = useState(null)
  const [search, setSearch] = useState('')
  const [semester, setSemester] = useState('all')
  const [queueFilter, setQueueFilter] = useState('pending')
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState(false)
  const [demo, setDemo] = useState(false)
  const [loading, setLoading] = useState(true)
  const role = session?.role

  async function api(path, options = {}, auth = session) {
    const headers = new Headers(options.headers)
    if (auth?.token) headers.set('Authorization', `Bearer ${auth.token}`)
    const response = await fetch(path, { ...options, headers })
    const data = await response.json().catch(() => null)
    if (!response.ok) {
      const detail = Array.isArray(data?.detail)
        ? data.detail.map(item => item.msg).join('; ')
        : data?.detail
      throw new Error(detail || `Request failed (${response.status})`)
    }
    return data
  }

  const json = (method, data) => ({
    method,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  })

  async function refresh(auth = session) {
    setLoading(true)
    try {
      const list = await api('/projects/listprojects', {}, auth)
      setProjects(Array.isArray(list) ? list : [])
      if (auth?.role === 'student') {
        const mine = await api('/apps/me', {}, auth)
        setApplications(Array.isArray(mine) ? mine : [])
      }
    } finally {
      setLoading(false)
    }
  }

  async function loadFacultyQueue(auth = session) {
    const list = await api('/admin/faculty', {}, auth)
    setFacultyQueue(Array.isArray(list) ? list : [])
  }

  useEffect(() => {
    refresh(null).catch(error => setError(`Could not load the register. Check the FastAPI server. ${error.message}`))
  }, [])

  async function run(action) {
    setBusy(true)
    setError('')
    setNotice('')
    try {
      await action()
    } catch (error) {
      setError(error.message)
    } finally {
      setBusy(false)
    }
  }

  function go(nextPage) {
    setPage(nextPage)
    setSelectedProject(null)
    setError('')
    setNotice('')
    setSearch('')
    setSemester('all')
  }

  function logout() {
    setSession(null)
    setApplications([])
    setApplicants([])
    setFacultyQueue([])
    go('register')
    if (demo) {
      setDemo(false)
      refresh(null).catch(error => setError(error.message))
    }
  }

  function preview() {
    setDemo(true)
    setSession(null)
    setProjects(sampleProjects)
    setApplications([])
    go('register')
    setNotice('Sample data only. No changes are sent to the server.')
    setLoading(false)
  }

  async function login(event, accountType) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    await run(async () => {
      const credentials = new URLSearchParams()
      credentials.set('username', String(form.get('username')))
      credentials.set('password', String(form.get('password')))
      const data = await api(`/${accountType}/login`, { method: 'POST', body: credentials }, null)
      const auth = { role: accountType, id: tokenSubject(data.access_token), token: data.access_token }
      setSession(auth)
      setDemo(false)
      go(accountType === 'admin' ? 'admin-dashboard' : 'register')
      await refresh(auth)
      if (accountType === 'admin') await loadFacultyQueue(auth)
    })
  }

  async function viewApplicants(project) {
    await run(async () => {
      const result = await api(`/projects/${project.id}/apps`)
      setApplicants(Array.isArray(result) ? result : [])
      setSelectedProject(project)
      setPage('applicants')
    })
  }

  async function reviewFaculty(faculty, decision) {
    await run(async () => {
      await api(`/admin/${faculty.id}`, json('PATCH', { status: decision }))
      await loadFacultyQueue()
      setNotice(`Registration ${decision}.`)
    })
  }

  const isMine = page === 'mine'
  const visibleProjects = useMemo(() => projects.filter(project => (
    (!isMine || Number(project.faculty_id) === session?.id)
    && (semester === 'all' || String(project.semester) === semester)
    && [project.title, project.description, project.requirements]
      .join(' ').toLowerCase().includes(search.toLowerCase())
  )), [projects, isMine, session?.id, semester, search])

  const visibleFaculty = facultyQueue.filter(item => (
    queueFilter === 'all' || item.status === queueFilter
  ))
  const nav = (target, label, count) => (
    <button className={`nav ${page === target ? 'active' : ''}`} onClick={() => go(target)} key={target}>
      <span>{label}</span>{count !== undefined && <small>{count}</small>}
    </button>
  )

  return (
    <div className="shell">
      <aside>
        <div className="brand"><span className="mark">CV</span><div>CampusVault<small>Department of Computer Science</small></div></div>
        <div className="side-label">WORKSPACE</div>
        {nav('register', 'Project register', projects.length)}
        {role === 'student' && nav('applications', 'My applications', applications.length)}
        {role === 'faculty' && <>{nav('mine', 'My projects')}{nav('create', 'Create project')}</>}
        {role === 'admin' && nav('admin-dashboard', 'Faculty review', facultyQueue.length)}
        <div className="side-label">ACCOUNT</div>
        {!role ? <>
          {nav('student-login', 'Student sign in')}
          {nav('faculty-login', 'Faculty sign in')}
          {nav('admin-login', 'Admin sign in')}
          {nav('student-signup', 'Student registration')}
          {nav('faculty-signup', 'Faculty registration')}
        </> : <button className="nav" onClick={logout}>Sign out</button>}
        <div className="side-bottom"><span className="dot" /> {demo ? 'Sample workspace' : 'Department prototype'}<small>Islamic University of Science &amp; Technology</small></div>
      </aside>

      <main>
        <header><span>Computer Science <b>/</b> {page.replaceAll('-', ' ')}</span>
          <div>{role ? <span className="identity">{role}{session.id ? ` · #${session.id}` : ''}</span> : <button className="quiet" onClick={() => go('student-login')}>Sign in ↗</button>}</div>
        </header>

        <div className="content">
          {error && <div role="alert" className="message error">{error} {!role && !demo && <button onClick={preview}>Open sample preview</button>}</div>}
          {notice && <div role="status" className="message">{notice}</div>}

          {['register', 'mine'].includes(page) && <>
            <div className="heading"><div><div className="kicker">DEPARTMENT / PROJECTS</div><h1>{isMine ? 'My projects' : 'Project register'}</h1><p>Faculty-led projects and student applications.</p></div>
              {role === 'faculty' ? <button className="primary" onClick={() => go('create')}>+ New project</button> : !role && <button onClick={() => go('student-signup')}>Register as student</button>}
            </div>
            <div className="summary"><div><small>Listed projects</small><strong>{projects.length.toString().padStart(2, '0')}</strong></div><div><small>Semesters represented</small><strong>{new Set(projects.map(project => project.semester)).size.toString().padStart(2, '0')}</strong></div><div><small>{role === 'student' ? 'Your applications' : 'Access'}</small><strong className="word">{role === 'student' ? applications.length : role || 'Guest'}</strong></div></div>
            <div className="toolbar"><input aria-label="Search projects" placeholder="Search title, description or skills" value={search} onChange={event => setSearch(event.target.value)} /><select aria-label="Semester" value={semester} onChange={event => setSemester(event.target.value)}><option value="all">All semesters</option>{Array.from({ length: 8 }, (_, index) => <option key={index} value={index + 1}>Semester {index + 1}</option>)}</select><button disabled={busy || demo} onClick={() => run(() => refresh())}>Refresh</button></div>
            <div className="table-label"><span>PROJECT / REQUIREMENTS</span><span>SEMESTER</span><span>DEADLINE</span><span>APPLICATION</span></div>
            {loading ? <p>Loading projects…</p> : visibleProjects.length === 0 ? <div className="empty">No matching projects.</div> : visibleProjects.map(project => {
              const application = applications.find(item => item.project_id === project.id)
              return <article className="project" key={project.id}><div><small className="ref">PRJ / {String(project.id).padStart(3, '0')}</small><h2>{project.title}</h2><p>{project.description}</p><div className="requirements">{project.requirements}</div></div><div><small className="mobile-label">Semester</small>{project.semester}</div><div><small className="mobile-label">Deadline</small>{formatDate(project.deadline)}</div><div className="project-action">
                {role === 'student' ? application ? <Status value={application.status} /> : <button disabled={busy || demo} onClick={() => { if (confirm('Apply to this project?')) run(async () => { await api(`/projects/${project.id}/apply`, { method: 'POST' }); await refresh(); setNotice('Application submitted.') }) }}>Apply ↗</button> : role === 'faculty' && Number(project.faculty_id) === session.id ? <button disabled={busy || demo} onClick={() => viewApplicants(project)}>Applicants ↗</button> : !role ? <button onClick={() => go('student-login')}>Sign in to apply</button> : <span className="muted">—</span>}
              </div></article>
            })}
            <div className="endnote">{visibleProjects.length} of {projects.length} projects · {demo ? 'Illustrative records' : 'Department register'}</div>
          </>}

          {['student-login', 'faculty-login', 'admin-login'].includes(page) && <>
            <div className="kicker">ACCOUNT / ACCESS</div><h1>{page === 'admin-login' ? 'Admin sign in' : page === 'faculty-login' ? 'Faculty sign in' : 'Student sign in'}</h1>
            <form className="form" onSubmit={event => login(event, page === 'admin-login' ? 'admin' : page === 'faculty-login' ? 'faculty' : 'student')}>
              <label>{page === 'student-login' ? 'Roll number' : 'Email'}<input name="username" type={page === 'student-login' ? 'text' : 'email'} autoComplete="username" required /></label>
              <label>Password<input name="password" type="password" autoComplete="current-password" required /></label>
              <button className="primary" disabled={busy}>{busy ? 'Please wait…' : 'Sign in'}</button>
              {page === 'faculty-login' && <p className="form-note">New faculty? <button type="button" className="inline-link" onClick={() => go('faculty-signup')}>Register for review</button></p>}
            </form>
          </>}

          {['student-signup', 'faculty-signup'].includes(page) && <>
            <div className="kicker">ACCOUNT / REGISTRATION</div><h1>{page === 'faculty-signup' ? 'Faculty registration' : 'Student registration'}</h1>
            <p>{page === 'faculty-signup' ? 'Submit your details for department review. Faculty access is available after approval.' : 'Create an account to apply for department projects.'}</p>
            <form className="form" onSubmit={event => { event.preventDefault(); const form = new FormData(event.currentTarget); run(async () => {
              if (page === 'faculty-signup') {
                const data = await api('/faculty/signup', json('POST', { name: form.get('name'), email: form.get('email'), password: form.get('password') }), null)
                go('faculty-login')
                setNotice(`Registration submitted. Current status: ${data.status || 'pending'}. You can sign in after approval.`)
              } else {
                await api('/student/signup', json('POST', { rollno: form.get('rollno'), password: form.get('password'), semester: Number(form.get('semester')) }), null)
                go('student-login')
                setNotice('Account created. Sign in to continue.')
              }
            }) }}>
              {page === 'faculty-signup' ? <><label>Full name<input name="name" autoComplete="name" required /></label><label>Faculty email<input name="email" type="email" autoComplete="email" required /></label></> : <><label>Roll number<input name="rollno" required /></label><label>Semester<input name="semester" type="number" min="1" max="8" required /></label></>}
              <label>Password<input name="password" type="password" minLength="5" autoComplete="new-password" required /><small className="muted">The current API requires at least 5 characters.</small></label>
              <button className="primary" disabled={busy}>{busy ? 'Please wait…' : page === 'faculty-signup' ? 'Submit for review' : 'Create account'}</button>
            </form>
          </>}

          {page === 'create' && role === 'faculty' && <><div className="kicker">FACULTY / PROJECTS</div><h1>New project</h1><form className="form" onSubmit={event => { event.preventDefault(); const form = Object.fromEntries(new FormData(event.currentTarget)); run(async () => { await api('/projects/', json('POST', { ...form, semester: Number(form.semester) })); go('mine'); await refresh(); setNotice('Project published.') }) }}><label>Project title<input name="title" required /></label><label>Description<textarea name="description" rows="5" required /></label><label>Requirements<textarea name="requirements" rows="3" required /></label><label>Semester<input name="semester" type="number" min="1" max="8" required /></label><label>Deadline<input name="deadline" type="date" required /></label><button className="primary" disabled={busy}>Publish project</button></form></>}

          {page === 'applications' && role === 'student' && <><div className="heading"><div><div className="kicker">STUDENT / APPLICATIONS</div><h1>My applications</h1></div><button disabled={busy} onClick={() => run(() => refresh())}>Refresh</button></div><div className="summary">{['pending', 'accepted', 'rejected'].map(status => <div key={status}><small>{status}</small><strong>{applications.filter(item => item.status === status).length}</strong></div>)}</div>{applications.length ? applications.map(application => <article className="application" key={application.id}><div><small className="ref">APP / {application.id}</small><h2>{projects.find(project => project.id === application.project_id)?.title || `Project #${application.project_id}`}</h2><p>Applied {formatDate(application.created_at)}</p></div><Status value={application.status} /></article>) : <div className="empty">No applications yet.</div>}</>}

          {page === 'applicants' && selectedProject && role === 'faculty' && <><button className="quiet back" onClick={() => go('mine')}>← My projects</button><div className="kicker">FACULTY / APPLICANTS</div><h1>{selectedProject.title}</h1><p>{applicants.length} applications</p>{applicants.length ? applicants.map(applicant => <article className="application" key={applicant.id}><div><h2>{applicant.student?.rollno || 'Unknown student'}</h2><p>Semester {applicant.student?.semester} · {formatDate(applicant.created_at)}</p></div><Status value={applicant.status} /><div className="decision">{['accepted', 'rejected', 'pending'].filter(status => status !== applicant.status).map(status => <button key={status} disabled={busy || demo} onClick={() => run(async () => { await api(`/apps/${applicant.id}`, json('PATCH', { status })); setApplicants(await api(`/projects/${selectedProject.id}/apps`)); setNotice('Decision updated.') })}>{status === 'accepted' ? 'Accept' : status === 'rejected' ? 'Reject' : 'Reset'}</button>)}</div></article>) : <div className="empty">No applicants yet.</div>}</>}

          {page === 'admin-dashboard' && role === 'admin' && <>
            <div className="heading"><div><div className="kicker">ADMIN / FACULTY</div><h1>Faculty registrations</h1><p>Review requests for faculty access.</p></div><button disabled={busy} onClick={() => run(() => loadFacultyQueue())}>Refresh</button></div>
            <div className="summary"><div><small>Pending</small><strong>{facultyQueue.filter(item => item.status === 'pending').length}</strong></div><div><small>Accepted</small><strong>{facultyQueue.filter(item => item.status === 'accepted').length}</strong></div><div><small>Rejected</small><strong>{facultyQueue.filter(item => item.status === 'rejected').length}</strong></div></div>
            <div className="toolbar"><label className="filter-label">Show<select aria-label="Registration status" value={queueFilter} onChange={event => setQueueFilter(event.target.value)}><option value="pending">Pending</option><option value="accepted">Accepted</option><option value="rejected">Rejected</option><option value="all">All statuses</option></select></label></div>
            {facultyQueue.length === 0 ? <div className="empty">The faculty queue is empty, or the backend list endpoint is not available. This page expects <code>GET /admin/faculty</code>.</div> : visibleFaculty.length === 0 ? <div className="empty">No registrations match this filter.</div> : visibleFaculty.map(faculty => <article className="application faculty-row" key={faculty.id}><div><small className="ref">FAC / {String(faculty.id).padStart(3, '0')}</small><h2>{faculty.name}</h2><p>{faculty.email}</p><small className="muted">{faculty.reviewed_at ? `Reviewed ${formatDate(faculty.reviewed_at)}` : 'Awaiting review'}</small></div><Status value={faculty.status} />{faculty.status === 'pending' && <div className="decision"><button disabled={busy} onClick={() => reviewFaculty(faculty, 'accepted')}>Accept</button><button disabled={busy} onClick={() => reviewFaculty(faculty, 'rejected')}>Reject</button></div>}</article>)}
          </>}
        </div>
        <footer>CampusVault <span>Department prototype · Not an official university service</span></footer>
      </main>
    </div>
  )
}

createRoot(document.getElementById('root')).render(<App />)
