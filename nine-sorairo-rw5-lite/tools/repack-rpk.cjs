// Packaging revision: STORE already-compressed JPG/PNG, DEFLATE level 9 text/font/js/json, then apply r1 16-byte alignment & re-sign.
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { createRequire } = require('module');

function footerOffset(raw) {
  for (let i = raw.length - 22; i >= Math.max(0, raw.length - 65557); i--) {
    if (raw.readUInt32LE(i) === 0x06054b50 && i + 22 + raw.readUInt16LE(i + 20) === raw.length) {
      return i;
    }
  }
  throw Error('ZIP footer not found');
}

function sized(raw, offset) {
  if (offset + 4 > raw.length) throw Error('Truncated signature');
  const end = offset + 4 + raw.readUInt32LE(offset);
  if (end > raw.length) throw Error('Truncated signature');
  return { data: raw.subarray(offset + 4, end), end };
}

function outerCertificate(raw, start, central) {
  for (let offset = start + 8; offset < central - 24; ) {
    const length = Number(raw.readBigUInt64LE(offset));
    if (length < 4 || offset + 8 + length > central - 24) throw Error('Invalid signature entry');
    if (raw.readUInt32LE(offset + 8) === 0x1000101) {
      const signers = sized(raw.subarray(offset + 12, offset + 8 + length), 0).data;
      const signer = sized(signers, 0).data;
      const signed = sized(signer, 0).data;
      const digests = sized(signed, 0);
      const certificates = sized(signed, digests.end).data;
      return sized(certificates, 0).data;
    }
    offset += 8 + length;
  }
  throw Error('Package certificate not found');
}

async function repackRpk(input, output, toolkit) {
  const requireToolkit = createRequire(path.join(path.resolve(toolkit), 'package.json'));
  const JSZip = requireToolkit('jszip');
  const algorithmPath = requireToolkit.resolve('@aiot-toolkit/packager/lib/signature/algorithm');
  const { doSign } = require(algorithmPath);
  const pem = path.join(path.dirname(algorithmPath), '../pem');
  const key = fs.readFileSync(path.join(pem, 'private.pem'));
  const cert = fs.readFileSync(path.join(pem, 'certificate.pem'));
  const original = fs.readFileSync(input);
  const origFooter = footerOffset(original);
  const origCentral = original.readUInt32LE(origFooter + 16);
  if (original.subarray(origCentral - 16, origCentral).toString() !== 'RPK Sig Block 42') {
    throw Error('Expected signed RPK');
  }
  const origBlockLen = Number(original.readBigUInt64LE(origCentral - 24)) + 8;
  const origStart = origCentral - origBlockLen;
  if (!outerCertificate(original, origStart, origCentral).equals(new crypto.X509Certificate(cert).raw)) {
    throw Error('r1 packaging supports the compatible toolkit development certificate only');
  }

  const origZip = await JSZip.loadAsync(original, { checkCRC32: true });
  const newZip = new JSZip();
  const files = [];
  let storedCount = 0;
  let deflatedCount = 0;

  for (const name of Object.keys(origZip.files)) {
    const entry = origZip.files[name];
    if (entry.dir) {
      newZip.folder(name.replace(/\/$/, ''));
      continue;
    }
    const buf = await entry.async('nodebuffer');
    files.push({
      name,
      hash: crypto.createHash('sha256').update(buf).digest(),
    });
    const isMedia = /\.(jpe?g|png)$/i.test(name);
    if (isMedia) {
      storedCount++;
      newZip.file(name, buf, {
        date: entry.date,
        compression: 'STORE',
      });
    } else {
      deflatedCount++;
      newZip.file(name, buf, {
        date: entry.date,
        compression: 'DEFLATE',
        compressionOptions: { level: 9 },
      });
    }
  }

  const unsignedBase = await newZip.generateAsync({ type: 'nodebuffer' });
  let signed = doSign(unsignedBase, files, key, cert);

  const footer = footerOffset(signed);
  const central = signed.readUInt32LE(footer + 16);
  const blockLength = Number(signed.readBigUInt64LE(central - 24)) + 8;
  const start = central - blockLength;
  const extra = (1 - (signed.length % 16) + 16) % 16;
  if (extra) {
    const unsigned = Buffer.concat([signed.subarray(0, start), signed.subarray(central), Buffer.alloc(extra, 32)]);
    const unsignedFooter = footer - blockLength;
    unsigned.writeUInt32LE(start, unsignedFooter + 16);
    unsigned.writeUInt16LE(signed.readUInt16LE(footer + 20) + extra, unsignedFooter + 20);
    const resigned = doSign(unsigned, files, key, cert);
    if (!Buffer.isBuffer(resigned) || resigned.length !== signed.length + extra) {
      throw Error('Unexpected signed size');
    }
    signed = resigned;
  }

  await JSZip.loadAsync(signed, { checkCRC32: true });
  if (signed.length >= 4000000) throw Error('Package exceeds 4,000,000-byte (4 MB) cap: ' + signed.length);
  fs.writeFileSync(output, signed);
  return {
    bytes: signed.length,
    sha256: crypto.createHash('sha256').update(signed).digest('hex'),
    extraZipCommentBytes: extra,
    storedFiles: storedCount,
    deflatedFiles: deflatedCount,
  };
}

module.exports = { repackRpk };
if (require.main === module) {
  const [input, output] = process.argv.slice(2);
  if (!input || !output) throw Error('Usage: node tools/repack-rpk.cjs INPUT.rpk OUTPUT.rpk');
  const toolkit = process.env.WATCH_COMPAT_TOOLKIT || 'D:/DSH/baseline/node_modules/aiot-toolkit';
  repackRpk(input, output, toolkit)
    .then((result) => console.log('R1_PACKAGING', JSON.stringify(result)))
    .catch((error) => {
      console.error(error.message);
      process.exitCode = 1;
    });
}
