// One email to Resend's own test inbox, to know the key and the address work.
//   RESEND_API_KEY=... MAIL_FROM=... node coop/tools/mail-check.mjs
import { send } from '../src/mail.js';
import { addressIn } from './prepare.mjs';

const env = { RESEND_API_KEY: process.env.RESEND_API_KEY, MAIL_ADDRESS: addressIn(process.env.MAIL_FROM) };
try {
  await send(env, [{ to: 'delivered@resend.dev', subject: 'Test', text: 'Sent by the deploy.' }]);
  console.log('Email: working.');
} catch (err) {
  console.log(`Email: NOT working (${err.message}).`);
}
