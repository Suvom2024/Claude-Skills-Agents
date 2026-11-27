/**
 * Stage 5 — answering an incoming Travel Rule request.
 *
 * One call confirms the address and says whose it is. Two flags on the
 * transaction say whether an answer is still owed. A confirmation without the
 * user's data returns 200 but leaves the exchange at onHold until it expires.
 *
 * Budget: the counterparty's confirmation timeout can be as short as 10
 * seconds, and that covers webhook delivery plus your call. Do the work on
 * the request path, not on a queue you drain every minute.
 */

const crypto = require('crypto');

const BASE = process.env.SUMSUB_BASE || 'https://api.sumsub.com';
const APP_TOKEN = process.env.SUMSUB_APP_TOKEN;
const SECRET = process.env.SUMSUB_SECRET_KEY;

function sign(method, pathWithQuery, body = '') {
  const ts = Math.floor(Date.now() / 1000);
  const sig = crypto
    .createHmac('sha256', SECRET)
    .update(ts + method.toUpperCase() + pathWithQuery + body)
    .digest('hex');
  return {
    'X-App-Token': APP_TOKEN,
    'X-App-Access-Ts': String(ts),
    'X-App-Access-Sig': sig,
    'Content-Type': 'application/json',
    Accept: 'application/json',
  };
}

async function call(method, pathWithQuery, payload) {
  const body = payload === undefined ? '' : JSON.stringify(payload);
  const res = await fetch(BASE + pathWithQuery, {
    method,
    headers: sign(method, pathWithQuery, body),
    body: body || undefined,
  });
  if (!res.ok) throw new Error(`${method} ${pathWithQuery} -> ${res.status} ${await res.text()}`);
  return res.json();
}

const getTransaction = (txnId) => call('GET', `/resources/kyt/txns/${txnId}/one`);

/** The wallet is ours. Send applicantId, or the participant inline — never neither. */
const confirmOwnership = (txnId, owner) =>
  call('POST', `/resources/kyt/txns/${txnId}/ownership/confirmed`, owner);

/** The wallet is not ours. Final: the exchange ends at unconfirmedOwnership. */
const rejectOwnership = (txnId) =>
  call('POST', `/resources/kyt/txns/${txnId}/ownership/unconfirmed`);

/**
 * Look the address up in your own systems.
 * Returning { ours: false } rejects the exchange — only do that when the
 * address genuinely is not yours. Rejecting to avoid the work stops your
 * user's transfer.
 */
async function resolveOwner(address /*, memo */) {
  // return { ours: true, applicantId: '...' }             // known applicant
  // return { ours: true, participant: { firstNameEn: ... } } // not a Sumsub applicant
  // return { ours: false }
  throw new Error('implement resolveOwner against your address book');
}

async function handleIncomingRequest(txnId) {
  const txn = await getTransaction(txnId);

  if (!txn.travelRuleInfo) return { skipped: 'not a Travel Rule transaction' };

  // Both flags false: nothing is owed — an exchange we started, an answer
  // taken from stored data, or a retried webhook.
  const addressPending = txn.needMasking === true;
  const userPending = txn.travelRuleInfo.needApplicantOwnershipConfirmation === true;
  if (!addressPending && !userPending) return { skipped: 'no answer owed' };

  const address = txn.data?.applicant?.paymentMethod?.accountId;
  const memo = txn.data?.applicant?.paymentMethod?.memo;
  const owner = await resolveOwner(address, memo);

  if (!owner.ours) {
    // An address already confirmed from stored data cannot be rejected.
    if (!addressPending) throw new Error(`address ${address} is registered as ours but not recognised`);
    await rejectOwnership(txnId);
    return { answered: 'unconfirmedOwnership' };
  }

  const answered = await confirmOwnership(
    txnId,
    owner.applicantId
      ? { applicantId: owner.applicantId }
      : { applicantParticipant: owner.participant },
  );

  return { answered: answered.travelRuleInfo?.status };
}

/**
 * Webhook receiver. Verify the signature against your webhook secret before
 * trusting the payload — omitted here for brevity, see
 * https://docs.sumsub.com/docs/verify-webhook-payload-signatures
 *
 * Ack fast and do the work inline: a 10-second budget does not survive a queue.
 * Deliveries are not guaranteed to be unique — make this idempotent, which the
 * two flags already give you for free.
 */
async function onWebhook(req, res) {
  // kytTxnId is Sumsub's transaction id — the one the API paths take.
  // kytDataTxnId is the txnId you supplied when the transaction was created.
  const { type, kytTxnId, kytDataTxnId } = req.body;
  if (type !== 'applicantKytTxnCreated' || !kytTxnId) return res.sendStatus(200);

  try {
    const result = await handleIncomingRequest(kytTxnId);
    console.log('travel rule answered', kytDataTxnId, result);
  } catch (err) {
    // Alert on this. Nothing re-delivers the request, and the counterparty is
    // holding a transfer while you are silent.
    console.error('travel rule answer failed', kytDataTxnId, err);
  }
  res.sendStatus(200);
}

module.exports = { handleIncomingRequest, onWebhook };
