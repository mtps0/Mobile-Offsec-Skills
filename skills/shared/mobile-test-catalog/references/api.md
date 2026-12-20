# API test catalog

## Authentication

| Test | MASVS | Objective |
|---|---|---|
| JWT algorithm confusion | `MASVS-AUTH-1` | Test `alg:none`, HS256 with the public key, truncated signature and empty signature against the tokens from `/auth/token` |
| User enumeration | `MASVS-AUTH-1` | Compare code, body and timing between a valid and an invalid user at login |
| Session revocation | `MASVS-AUTH-1` | Log out and reuse the bearer against an authenticated read |
| Rate limiting in authentication | `MASVS-AUTH-1` | 100 wrong credentials against the login endpoints in less than 10 seconds |
| Divergence between login endpoints | `MASVS-AUTH-1` | Repeat the same flow on the three authentication endpoints and compare responses |
| Registration oracle | `MASVS-AUTH-1` | Send `/auth/register` with field combinations against the real backend |

### User enumeration by timing

The message may be unified and the clock gives it away: login only pays for hash verification
when the account exists. Measure before writing.

- The two classes are interleaved in the same loop: one request for an existing account and one for
  a nonexistent one, repeated five or ten times, and the median of each class is compared. Without
  interleaving, server noise swallows the signal: a batch of three consecutive samples gave
  244 ms for the nonexistent one and 233-413 ms for the real ones, with no separation, while the
  same account in the interleaved loop gave 213 ms versus 490 ms.
- The identical 401 in both cases is the norm. The difference is in the clock: 0.14 s for a
  nonexistent email versus 0.51 s for a real account, factor 3.7, measured with three and six
  samples from the same host.
- The margin is per account, not per tenant. In the same environment one account gave a 277 ms
  difference and three peers between 42 and 83 ms, so a single account does not describe the
  others. Each email you want to claim is measured and the table is given with the difference for
  each one.
- A fixed threshold does not work as a filter. With interleaved samples and non-overlapping ranges,
  40-80 ms sustained is a signal. Without interleaving, a 260 ms median disappears. What decides it
  is that the samples do not overlap, and the margin is reported together with the baseline warning.
- To expand the list of existing emails they are read from the API itself: the login response or a
  user read endpoint may list other accounts of the same tenant. With that the oracle is tested
  with ten accounts from the same tenant, not just one.
- It is scored as CWE-204 with `VC:L`, which in CVSS 4.0 is 6.9 with `AV:N/PR:N`.
- Failed attempts go against a lab account and with a cap: two or three. Three did not lock the
  account in the reference case. If a 429 or a lockout appears, stop and the lockout becomes the
  evidence.
- The whole measurement goes to `evidence/<ID>/excerpt.txt` with the samples and the medians: the
  number is the proof.

## Authorization

| Test | MASVS | Objective |
|---|---|---|
| IDOR sweep on read | `MASVS-AUTH-1` | Replace the user identifier and the record identifier in reads with another user's values |
| BOLA sweep on write | `MASVS-AUTH-1` | Send someone else's `userId` with your own bearer on state-changing endpoints |
| PIN brute force between users | `MASVS-AUTH-3` | Chain `/pin/generate` with `/pin/validate` using the victim's identifier |
| Unauthenticated access to payment gateway | `MASVS-AUTH-1` | Test `/payments/<id>` without a bearer, varying the identifier |

### Cross-write: marker, two accounts and a 200 that proves nothing

- A `200` with a success message does not say which account was written to. A body with a
  nonexistent identifier can return `Saved successfully` and create nothing.
- The blind test is worthless. Sending the same values the victim already has produces no
  visible change even if the server writes to their record. A unique marker value is needed in a
  field that can be read afterwards, for example the email.
- Order with two of your own accounts: send from A the id of B with the marker, read B with B's
  token and read A as well. If the marker appears in B, there is a cross-write. If it appears in
  A, the server binds the write to the token and ignores the id in the body.
- If the marker appears in the sender's account, the finding is not BOLA. What remains is the
  misleading success and the lack of identifier validation, which is informative and is reported as
  an integrity failure, not an authorization one.
- Before replaying a captured body, check that identity fields travel intact: length, number of
  digits and absence of asterisks in the phone or email. The endpoint usually replaces the whole
  object, so a body with the phone masked by the export writes a masked phone and leaves the
  account without access.
- Never against a third party's id without written authorization. Two of your own accounts prove
  the same thing without touching other people's data.
- When replaying, replicate the mobile client headers, and in particular the `User-Agent` of the
  captured app. Two reasons: a host with Cloudflare responds `error 1010` to a script `User-Agent`
  and the failure is confused with an API block, and the library's default `User-Agent`
  (`python-requests/2.x`, `Python-urllib`, bare `curl`) reveals the tool being used to probe. That
  value must not identify the analyst or the agent: environment brands, agent or model
  names and the tool name are not used. The header is set by hand on each request and `Origin`
  and `X-Requested-With` are also preserved as they traveled in the capture, because the server may
  look at them even if they later do not change the response.

## Information disclosure

### Read: the identifier in the path may mean nothing

Before declaring an IDOR, check whether the server uses the identifier. The same request is
repeated with your own identifier, a previous one, a later one and one that does not exist, and
the hashes of the bodies are compared. If all four are identical byte for byte, the path
identifier is ignored and the response is bound to the token. It is a negative test: it is
documented with the hash table and the finding is closed.

The variants are informative and cheap: without an identifier, with a trailing slash, with extra
segments in the path and without `Authorization`. A 404 with a debug page, a 301 and a 200 with
the same body describe the framework's real routing and save the cross test.

| Test | MASVS | Objective |
|---|---|---|
| Verbose exceptions | `MASVS-STORAGE-2` | Send malformed payloads and collect framework exception messages |
| Header enumeration | `MASVS-STORAGE-2` | Capture all response headers from all endpoints |
| CORS policy | `MASVS-NETWORK-1` | Repeat with different `Origin` and inspect `Access-Control-*` |
| Sequential identifiers | `MASVS-PRIVACY-2` | Register two users and compare internal identifiers |
| Activation by key or link | `MASVS-AUTH-1` | Send the key or activation code without a session and check whether it returns internal data the flow does not need: internal ids, password hashes, coordinates, other tenants' records |

### Controls that only exist in the client

Every validation seen in the interface is replayed as is, skipping the screen. If the
server accepts the value, the finding is the absence of validation on the server, and the error
message the interface shows while saving is the visual proof, not the defect.

- Email format: send `"><script>alert(1)</script>` and read it later in the profile. Saved and
  returned literally confirms there is no validation. That does not make it XSS: XSS requires a
  render point that does not escape. It is reported as missing validation and the render remains as
  a note for the client to review in their other consumers.
- Verification codes compared on the device: if the server issues the token without validating
  the code, the finding is on the server and the client one is a duplicate.
- Second factor turned on: registration is repeated in a tenant that has the feature active and the
  token response is read. If the verification code travels in the same body as the token, the
  factor does not exist on the server side. The second check is the one that closes the case: look
  for that code in the body of every request in the capture. If it appears in none and the token
  already opens data before typing it, the comparison is on the device and the code screen is
  decorative. The flag that turns that screen on is not always the obvious one: there can be two
  flags with a similar name and the active one may not be named like that.
- Status flags that look like verification flags: if they arrive active without having done the
  step that activates them, the flag proves nothing and does not support a finding.

### Repeated signup: check idempotency

Repeat the same signup request twice and compare the returned identifier. If each call creates a
new record for the same phone or the same email, there is unlimited signup: without a token,
without an activation key and without deduplication. It is integrity and resource abuse, and it
usually comes from the same endpoint that issues the token, so it is reported next to it.

Before concluding there is no deduplication, compare the identity parameter sent with the one from
the most recent capture, character by character. A phone that changed format or number between
captures creates distinct accounts by definition, and the 'deduplication failure' ends up being the
test's. If the returned identifier changes, repeat the send with the exact value from the latest
capture before writing anything.

### Password policy at signup: minimum and nothing else

- A `1` is rejected with `The Password field must be at least 8 characters`. With eight characters
  anything goes: `12345678` and `password` create the account and work to log in.
- That alone is not a finding: it is a minimal policy. It is noted as a shortcoming in the case
  status and only becomes a write-up if it adds up to a missing rate limiter at login, where the
  pair looks like a brute-force enabler.
- It is tested on your own accounts and they are deleted. You do not guess passwords of real
  production accounts.

### The duplicate that falls apart because of the scope field

Repeating a business identifier (an external id, a staff number) to see if signup accepts it
twice only works if the field that defines the scope travels in the signup. If the
server ignores that field (a tenant field, a location field) and the new record comes out with a null
scope while the original has one, the two are not in the same scope: the duplicate is not proven
and is not reported. It is noted as an inconclusive test with the missing field, and it is said
that with the scope set it would be closed.

### Write with a role: create the account and use the created account

A signup path that responds 200 with the lab account does not prove that anyone can use it. The
check is two steps and costs one request:

1. Create the object with the account that sends it.
2. Repeat the same call with the newly created account. If it returns 403, the path is tied to a
   role and the signup is an administration function, not an authorization flaw.

Without the second step you write "any authenticated user creates accounts" and the client takes
it apart as soon as they test with a normal user.

The created object covers what is usually missing: the second account for cross tests. It is noted
in the lab accounts list and in the residuals next to its identifier.

- Before treating the residual as permanent, look at `OPTIONS` on `{resource}/{id}`. If `Allow`
  brings `DELETE`, the test accounts are deleted with the token that created them and a `GET` is
  checked to return 404. The deletion leaves the tenant clean and is also the authorization test
  for the verb: the normal user created there must receive 403 on that `DELETE`. With the signup,
  the new account's 403 on signup, the 403 on deletion and the subsequent 404, the role model is
  closed with four responses.
- If `Allow` does not bring `DELETE`, the residual is noted with its id and it is said there is no
  way to delete it from the API.
- When the lab account is the tenant administrator, everything demonstrated with it is role
  behavior. The write-up declares it and the case status says there was no regular account: the
  ceiling of a regular user token is another thing, and a finding that only comes out with the
  administration account is downgraded or archived with that reason. If the client is not going to
  give more accounts, that ceiling is written as a coverage gap, it is not requested again.

### Body identity fields are usually ignored

Before writing mass assignment the saved object is read, not the signup response. Sending different
tenant and role values and receiving an identifier says nothing: you need to read the record
again and compare. If the server ignores those fields and forces the tenant and role from the
token, it is a control that works and is declared as such, not a finding.

In the signup the role fields are also tested: `is_admin`, `admin`, `role`, `role_id`,
`permissions`. They are sent together in a single call, you log in with the created account and
repeat an administration action: if it still returns 403, the fields are ignored. And when
comparing the administration account with the created one, the privilege usually does not appear
as a serialized field (the role value is the same in both), so the difference is not looked for
there nor deduced from it.

### The tenant field in PUT: the record changes tenant

That the POST ignores `tenant_id` says nothing about the PUT: they are different validations and
the PUT usually replaces the whole object. You create your own record, replay the same full body
with another tenant's `tenant_id` and read it back with the original token.

- If the PUT responds 200 with the new `tenant_id`, the record has moved: the next `GET` gives
  403 and the `DELETE` does too. A `PUT` to return it to your own tenant answers an error,
  because it is no longer yours. The damage is cross-tenant
  integrity (CWE-915) and the record is lost to whoever created it.
- You do not need a real tenant to prove it. A nonexistent, high `tenant_id` already proves that
  the field is not validated against the table, and that is the finding.
- The PUT is never sent with another real tenant's id. The record stays inside that tenant, only
  its administrator can delete it and from the case token it is unrecoverable. If it has already
  been done, the person responsible is notified at that moment with the record id and the email, so
  the client can delete it, instead of waiting until closing.
- The rule applies to any scope field in a PUT or PATCH (tenant, location, supplier): it is tested
  with an id that does not exist and stops there.

### File upload: the 200 does not validate the content

An endpoint that receives a file composed by the client, whether a results CSV or a serialized
JSON, is tested with content that should not pass:

- a parent identifier that does not exist
- garbage text without header or columns
- another tenant's identifier in the field that binds the record

If all three return the same success 200, the server does not validate the content. A rejection by
mime type when the field is empty is not data validation.

- Many of these paths have no read, so it cannot be checked that the row was saved. What is proven
  is that the wrapper is not validated, not that the write happens. The person responsible can
  withdraw the write-up for that reason: the 200 with garbage and no read back leaves the impact
  theoretical, and then it goes to `discarded.md` with that reason instead of entering the report.
- The real damage is in the silence: the client marks the row as sent with that 200, so a later
  server discard becomes data that never arrives and nobody detects it.
- Test files leave residue in the tenant and are noted with their name in the cleanup list, just
  like created accounts.

### A GET that returns a different identifier on each call

Two identical calls to the same path, without a token and with the subject identifier at zero, and
compare the returned identifier. If it changes and is sequential, the GET is inserting a row:
record creation without authentication, at a rate of one per request. It is confirmed with two more
calls before continuing the sweep, because if it writes, each previous sweep left as many rows as
requests and the client will find them in their census. The count of requests launched is declared
next to the finding, and the created rows enter the residuals list.

### Token rotation on reissue

A token that does not expire by time can die another way. Before assuming it is reusable
indefinitely, check whether issuing a new one invalidates the previous one:

1. Issue token A and use it against an authenticated endpoint. It must respond 200.
2. Issue token B with the same authentication request.
3. Use A again. If it responds 401 and B responds 200, there is only one valid token per account
   and each issuance rotates the previous one.

Both consequences are written, because they point in opposite directions:

- In the client's favor: a leaked token dies when the legitimate user authenticates again, so the
  lack of expiry weighs less than it seems.
- Against: anyone who knows the phone can reissue the token whenever they want, and that gives
  them a valid session and also expels the legitimate user at the same instant. It is account
  takeover and denial of service in a single request, and it works as a membership oracle.

For the test: a 401 mid-session with a token that used to work is usually a parallel reissue, not
an expiry. Check it before writing that the token expires.

### The logout that does not revoke

A `200 {"message":"Successfully logged out"}` does not prove that the bearer dies. The test is
three calls: login, logout with that token, and repeating an authenticated read with the same
token. If it still gives 200, the session is not revoked and the endpoint's promise is decorative.

- It happens in JWTs without a revocation list: the server validates the signature and the date
  and does not check whether the session was closed. It is checked on two or three different
  endpoints, not only the one used to log in, because the guard can vary by path.
- The 401 of a logout in an old capture is almost always expiry, not revocation. Before deducing
  anything decode the JWT's `exp` and compare it with the time in the response `Date`. A token
  issued a day earlier and used the next day gives 401 everywhere, not only on logout.
- The impact window is set by the token expiry. A one-hour JWT leaves the session alive at most
  that hour, so the vector carries `AT:P`, because the attacker must already have the token, and
  the write-up note says the window is bounded. If the person responsible wants a lower band, the
  vector is recalculated with the metrics that carry the limit (`PR:L` for the session that must be
  held, `VC:L` for what it grants), the label is not lowered leaving the number in the upper band.
- If in addition a new login does not invalidate the previous one (see rotation above), both tests
  are written together: neither reissuing nor logging out kills sessions.
- Before treating all revocation as absent, account deletion is tested: if the deleted user's token
  turns 401 on all paths, the server checks the user state on every request and the only missing
  revocation is that of logout. That data decides the recommendation (list by `jti`) and avoids
  writing that the system revokes nothing.

### Token lifetime: measure it before writing the write-up

Before writing the session write-up the bearer claims are read: `iat` and `exp` give the lifetime
by difference and that difference is the ceiling of the impact window. A one-hour JWT carries 3600
exact seconds and usually brings `iss`, `nbf`, `jti`, `sub` and `prv` as well.

- A `jti` issued and not consulted explains why logout does not revoke: the server marks each token
  with an identifier and does not look it up in any list. That sentence saves half a discussion in
  triage and gives the recommendation, a revocation list by `jti` or a minutes-long token with
  refresh.
- Refresh is not assumed, it is probed. They are POST paths with an empty body: `/api/auth/refresh`,
  `/api/auth/token/refresh`, `/api/auth/refresh-token`, `/api/token/refresh` and `/api/refresh`. A
  404 on all closes the way. Then the client code is checked for renewal logic or 401 handling: if
  there is none, each login adds a token and the previous ones live until their `exp`.
- The token lifetime goes in the PoC as its own section (`Token lifetime`) between what it proves
  and the limits. The vector does not model expiry and the note has to say how long the window
  lasts.

### The client chooses the tenant and the account is born inside

The tenant identifier travels as a path parameter in the endpoint that issues the token. The
account is created already bound to that tenant, before any registration: the subsequent read
returns the tenant block with name, address and locations if that tenant has data loaded.

- The registration step (the endpoint that completes the profile, and equivalents) does not change
  tenant, it only fills the profile: language, country, region and location. The location is what
  makes content that depends on it appear, for example the terms and conditions.
- Whether the tenant has content or not is checked by reading the response, it is not assumed.
  There are tenants with an empty record and a null tenant field and others with name, address and
  locations.
- An identifier consecutive to the engagement's is another tenant. Before touching it, decide
  whether it is a test one or a real tenant's, and leave it written down.
- Without completing the registration, what is proven is the signup and the token. If the response
  already brings the record and locations, that is cross-tenant reading and is written as such,
  separating what was seen from what was not.
- Completing the registration in someone else's tenant writes to another tenant's data: it is done
  only with written authorization and the body carries the minimum, without name or email.

### A 200 without authentication is not by itself disclosure

An endpoint that responds without `Authorization` may be returning public configuration. Before
stating that it exposes user data, read the response field by field and check that there is
something personal: name, phone, email, answers or documents. If it only brings the tenant, catalogs,
labels and legal texts, the finding is exposed configuration, not data, and the severity goes down.

An identifier that repeats in the response when it exists and goes back to zero when it does not
exist is an existence oracle, not a leak. It is reported as such and is not added to the disclosure.

Status codes are also an oracle. A `GET /api/user/<id>` that returns 200 if the user is from your
tenant, 403 if they exist in another and 404 if they do not exist lets you count how many users
there are and split them by tenant without reading any. Returning 404 in both cases closes it. And
if the same endpoint returns the complete record of another user, with their token field and the
rest of the model, that is exposure within the tenant: before escalating it you test whether that
value works as a bearer, and it is scored with what is demonstrated.

- The read 200 with the administration account decides nothing by itself, neither against nor in
  favor. It is repeated with a minimum-role user, who is created with that same account and deleted
  at the end. If the normal user also receives someone else's record, the read does not depend on
  the role and the write-up holds. If it only comes out with administration, it is role behavior.
- That a regular user sees another user's record within the same tenant may be the directory by
  design, and the client will argue about it. What is not a product decision is that the response
  brings credential fields (a password or a one-time code stored in the model) and personal data
  (phone, date of birth, address) to someone who does not manage users. The claim rests on that,
  not on the 200.
- The fields can come in the object and be empty: date of birth at zeros, password and code at
  null, address as an empty string. Before scoring the values of two or three records are read,
  not the keys. If only email, name and a token that is not valid as a bearer come out, the
  write-up is Low or is withdrawn.
- The ids and the path are not guessed when the operator asks where they come from: the login
  response returns your own id and the same response or a read endpoint may list other accounts of
  the tenant. The specific request is shown and the login line that gives the number, not an
  explanation from memory.

The exception is the inventory. When the platform is multi-tenant and the endpoint maps an integer
identifier to tenant data, the disclosure is not one tenant's record: it is the list of the
provider's customers with the name of their locations. That is not public configuration even if there
is no personal data, and for a provider that sells service to third parties their portfolio is
commercial information. A range is sampled (twenty consecutive identifiers are enough), it is noted
how many return locations and how many sites at most, and it is reported with that figure.

If the subject identifier can be set to zero and the response brings a real identifier of that
tenant in a subject field, the endpoint also discovers valid members. It goes in the same finding,
not another one.

### Framework debug page in a 404

A 404 that returns JSON with `exception`, `file`, `line` and `trace` is the framework's error
handler in debug mode. It brings absolute server paths, the framework version and the internal
structure. It is recorded as information disclosure, not as a test failure. It happens the same
with a 500 and with a 401, and none of the three requires a token: it is enough to call a protected
path without `Authorization` for the 401 to show the trace.

Read the absolute path: if the vhost is called `prd` or `prod` while the public host says preprod,
the served environment is not the one the client thinks. That is asked, not assumed. With a 500
you check whether the page gets to dump the SQL query or the environment. If it does, severity goes
up and it stops being informative.

If mid-engagement the 500s stop dumping the trace and answer `Server Error`, the debug
configuration has been disabled. The date and the change are noted in the case status, the previous
evidence is still valid with its date and the test is not repeated hoping the trace returns.

## Surface mapping

### Probe the surface with the capture token

Reading the capture is not testing the API. When a proxy export arrives the bearer is extracted and
read-only requests are launched with it: that is what is expected when the person responsible says
"test it yourself with curl". The map is built with two columns, without token and with token, over
a short list of paths (`/api`, `/api/login`, `/api/register`, `/api/auth/*`, `/api/user`,
`/api/tenant`, `/api/health`, `/api/password/email`, `/api/password/reset`, `/api/forgot`,
`/api/docs`, `/api/telescope`, `/api/_debugbar/open`) and read like this:

The Logger++ export is a list of objects with `Entry`, `Request` and `Response`. The URL and the
method go in `Request.URL` and `Request.Method`, the code in `Response.Status`, the body in
`Response.Body` and the raw request in `Request.AsBase64`. It is walked with its index to know
which entry corresponds to each step and the entry is chosen by method and path, not by order:
those that come out with `Response.Status` 401 and without an `Authorization` header in the request
are those launched without a token, and they are not valid as evidence of a protected path.

- Password recovery paths are called with an empty body. A 404 closes the second door, a 422 opens
  it and returns the schema with the email field.

- 404: does not exist in this deployment. With `Accept: application/json` the body brings the
  framework trace, which is another finding.
- 302 with `Location` to `/api/login`: exists behind the session middleware, the 302 is from the
  guard and not from the path being missing.
- 405 with `Allow`: exists with another method, and the header says which.
- 401 clean: exists and asks for a credential different from the token's.
- 200: the path lives, and with a token it may have changed.

What the app does not use is tested anyway. An endpoint the app does not call and that responds to
a normal user's bearer is over-exposure until cross access is demonstrated. `/api/tenant` returned
the whole tenant record, with locations and lists of internal permission ids. Authorization is
checked with the same bearer: different id forms gave 403, and a tenant parameter returned your own
tenant with 200 because the parameter is ignored. That 403 with a framework debug trace is the
trace coming back, not a control.

The cheap token checks, before accepting authentication as good: `alg: none` with an empty
signature (401), altered signature (302) and expired token from the previous day (302). CORS is
called with an invented origin and no `Access-Control-*` headers are returned: it is not reflected.

A 403 with a Cloudflare HTML page ("Attention Required") on an injection payload in the login is
the WAF, not the application: it is noted as a control that works and is not scored. A login
without `Content-Type` that returns 422 with the list of fields is clean validation, not a failure.

If the login brings an additional token field apart from the bearer, that value is tested as a
bearer before reporting it: if it responds the same as without a token, it is exposure and the
finding stays at Low. Model fields with a credential name (a password field, a one-time code field)
are reported as exposure even if they come as null in the lab account: they travel in the object
and can bring value for another role.

### Verbs per resource with OPTIONS, without writing

`OPTIONS` on each resource returns the `Allow` header with the real verbs and modifies nothing. An
`Allow: GET,HEAD,PUT,PATCH,DELETE` on `{resource}/{id}` says the write surface exists even if it has
not yet been exercised, and `POST` on the collection confirms signup. It is noted in the map and
the verb that writes is not launched without authorization.

- A broad `Allow` is not a finding, it is surface. What is reported is what is demonstrated with
  the allowed verb and with the role that allows it.
- With the verb map the cheap test is chosen: `GET` on the collection is usually allowed and the
  `DELETE` on your own identifier is only touched if the person responsible authorizes it.
- `OPTIONS` reveals paths that do not exist and are disguised by name collision:
  `/api/user/register` answers 405 on GET and on POST and `Allow: DELETE`, because the router reads
  it as `/api/user/{id}` with `register` as id. With `/api/register`, `/api/auth/register` and
  `/api/signup` at 404, there is no signup to test. A signup only exists if the path admits `POST`
  and returns 422 or an identifier.

### Tenant override by header

Frameworks that resolve the tenant in a middleware sometimes accept `X-Tenant-Id`, `X-Tenant` or
`X-User-Id` as a shortcut. The same requests are repeated with those headers and the identifier in
the response is compared with the token's. If it does not change, it is a control that works and
the doubt is closed with two requests. If it changes, it is the most expensive cross write or read
of the engagement.

### Expiry in the middle of a battery

If suddenly all requests start returning 401 or 302 when before they gave 200, the first thing is
to decode the bearer's `exp` and compare it with the time, not to look for the cause in the last
header that was added. A one-hour token dies mid-battery and the whole batch is read as if the
server had changed behavior. The token is renewed, the batch is repeated and only then is the
conclusion written.

### Census without pagination

A listing that returns the complete census, thousands of records and several MB in a single
response, and ignores `page` and `per_page`, is not a leak if authorization is correct. It is cost
per request and resource abuse. The size and number of records are measured, it is checked that a
lower-privilege user receives 403, and it is noted as a performance shortcoming in the case status,
not as disclosure in the log.

### A path read in the bundle is a hypothesis, not a finding

The JavaScript of a hybrid app names endpoints that no capture saw, because they live in branches
of the flow that were not walked: new user registration, verification steps, device
registration. They are extracted from the bundler chunks, not only from the main file, tracing the
HTTP client helper calls.

Before writing anything, call the path. Three possible results, and each changes the text:

- 404 with framework page: the path does not exist in this deployment, even if the code calls it.
- 405: it exists and only admits another method, which confirms the path and corrects the verb.
- 401: it exists and requires a guard the app token does not satisfy. Read the message to
  distinguish it: `Token required` is the custom middleware, `Unauthenticated.` is the framework's
  default guard, and that second case usually means the path belongs to the web portal and not to
  the app.

A claim of "without authentication" that only comes from the bundle falls on the first test and
drags down the credibility of the rest of the log. The same with the verb and the parameters: the
signature that appears in the JavaScript does not guarantee the server's.

### The 422 returns the body schema

When a write path rejects the body, the validation response enumerates the required fields with
their exact name. The captured body is sent as is, the whole 422 is read and the definitive body is
built with that list, instead of guessing.

- The response says more than the code: it distinguishes nested from flat fields, and whether an
  identity field goes at the root or inside an object. A nested body against a path that expects
  flat fields fails with "The X field is required" even if the data is present.
- Types also come out there: a number where the server expects a string gives 422 with the field
  name, and a subsequent sweep would fail entirely because of that.
- With the schema resolved, the same body works for the cross write test.
- Not all frameworks use 422. A server can answer **200** with the error map in the body
  (`{"error":{"field":["The ... field is required."]}}`). If the script only looks at the status
  code, it takes the request as good and does not see that the signup did not happen. The body is
  always read before declaring success or failure.
- The empty body (`{}`) against a write path is the cheapest probe: it does not write and returns
  the schema with the required fields. It is launched before building the definitive body and the
  person responsible is not asked to discover the field by trial and error.
- A uniqueness message in validation (`The login has already been taken`, `already exists`) is a
  user oracle: you ask about an email and the response says whether it is registered. It is
  reported as enumeration, not as a validation failure. The new email branch creates the record, so
  wait for an id in the response and delete it with `DELETE` at the end. And the oracle belongs to
  the role the path admits: in an administration signup the normal user receives 403, so you do
  not write "with any bearer" without testing it.
- A missing required field can come out as 500 with a framework trace instead of 422, sometimes
  with the model path (`app/Models/...`). It is the trace again and a validation 500: it is added to
  the verbose error write-up, it is not counted as the path schema.
- Body validation runs before authorization. On a path tied to a role, an empty body returns 422
  even if the token lacks the permission, and the 403 appears when repeating with the full body. If
  only the first code is read you write that the normal user passes authorization: the call with a
  valid body is sent before stating anything.
- The `login` index does not distinguish case or trailing spaces: `Demo@...` and `demo@... `
  answer the same `already taken` as the original. Signup does not work to manufacture a duplicate
  by varying case, and the existence oracle accepts those variants as the same email.


| Test | MASVS | Objective |
|---|---|---|
| Old API versions | `MASVS-CODE-2` | Test `/api/v1/`, `/api/v2/`, `/api/v4/` |
| Exposed Swagger or OpenAPI | `MASVS-STORAGE-2` | Request `/swagger/*` and variants |
| Non-production environment fingerprints | `MASVS-STORAGE-2` | Look for development or staging hostnames in specs and headers |
| Hidden endpoint sweep | `MASVS-STORAGE-2` | `/admin`, `/debug`, `/health`, `/metrics`, `/.env`, `/appsettings.json`, `/web.config`, `/trace.axd`, `/elmah.axd` |

## Business logic

| Test | MASVS | Objective |
|---|---|---|
| Push notification abuse | `MASVS-AUTH-1` | Review the payload shape and the authorization of `/push/send` |

## Injection

| Test | MASVS | Objective |
|---|---|---|
| SQL injection | `MASVS-CODE-4` | `OR 1=1`, `UNION SELECT`, `WAITFOR DELAY` in username, record number and filter parameters |
| XXE and XML deserialization | `MASVS-CODE-4` | Send `application/xml` to JSON endpoints |
| Path traversal | `MASVS-CODE-4` | `../` and `..%2F` in file selection parameters of `/records/<id>/pdf` and `/documents/<id>/pdf` |
| Mass assignment and parameter pollution | `MASVS-CODE-4` | Add `isAdmin`, `role`, `id`, `userId` to PUT and POST bodies |
| Verb tampering | `MASVS-AUTH-1` | GET, PUT, PATCH, DELETE, OPTIONS, HEAD and TRACE on POST JSON endpoints |
| SSRF | `MASVS-CODE-4` | Review every endpoint that accepts a URL field |

## Transport

| Test | MASVS | Objective |
|---|---|---|
| TLS configuration | `MASVS-NETWORK-1` | Inspect protocol suites and versions of the backend host |

## Brute force and rate limiting: sample, do not flood

Impact is modeled assuming there is no attempt limit: a small key space without a counter in the
response is a logic vulnerability even if the test is done by sampling, because the report
describes what the design allows, not what was launched. Modeling without limit and executing by
sampling are two different things and do not contradict each other.

A complete sweep of a key space against a client environment proves no more than a sample and
multiplies the risk: it loads the service, can block the IP at the WAF and exposes real client data
that the finding does not need. A range of 100,000 keys is 100,000 requests.

1. Sample of 150 random values from the range and 50 consecutive around a known value.
2. One or two threads, with 100 ms delay.
3. Measure three signals per response: status code, body length and time. The valid key usually
   returns much more body and sometimes more latency.
4. Look for 429, 403 and WAF pages. If they appear, there is a control and the sweep stops:
   the evidence becomes the block, not the catalog.
5. Note the exact number of requests launched, for the report and to avoid repeating.

### Sweep integrity: a broken sweep is not a negative result

Before reading the hit count, look at the error count. If all requests return 401, 422 or 500, the
test is broken and the zero means nothing. Usual causes: the endpoint requires a token even though
the client calls it without one, the body needs the fields as a string and they are sent as a
number, or the parameter name is not the one the server expects. One request is fixed, the whole
response is read and only then the range is launched.

- Separate counts: hits, errors and clean zeros. A sweep with errors is repeated, not reported.
- The HTTP status code is not enough as a discriminator. Many APIs always return 200 and wrap the
  result in the body, of the type `{"status":200,"message":"not found","data":""}`. Filtering by
  the internal status also gives false positives. The discriminator is the useful content, for
  example `data` non-empty with the field being looked for.
- Without ground truth there is no oracle. If the feature is off in the tenant, a range of zeros
  does not distinguish between a broken oracle and absence of data. Before sweeping, get a value
  known to be valid.
- The number of requests is noted in the evidence, with the range and the delay used.

### Absence of 429 is not absence of a limiter

A thousand requests at 2.7 per second without a single 429 do not prove there is no control:
limiters are rate-based, not cumulative, and the threshold is usually above the short burst rate.
Writing "no limiter" with that single sample is a false negative that falls as soon as the client
repeats it.

- To be able to state the absence you have to test near the rate the attack would go at: a
  one-minute burst with several threads. If the 429 appears, the sweep closes immediately and the
  result becomes the control, with its measured window.
- The threshold is between the rate it withstands and the rate that blocks, the interval is noted,
  not an invented number.
- With several threads the real ceiling is set by latency and the TLS handshake of each request.
  Measure with a short burst before promising an ETA: the theoretical calculation from the average
  latency falls short and the promise breaks itself.
- Zero hits in a thousand implies density below 0.3%. That is said before launching the full
  space: although it is technically possible, it returns a handful of records and the cost in
  hours and load on the client is not justified.


If the complete catalog has to be demonstrated, it is done with written authorization and an agreed
window, never on your own initiative. Before launching any sweep against a client environment,
check that the signed scope covers it.
