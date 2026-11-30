"""Spec 02 acceptance. Red until SecureLog is implemented (build step 1).

Contract note: encrypted chunk blobs are written as `*.blob` under the log dir."""

from partnerlink.log.secure_log import SecureLog


def test_append_and_verify_ok(tmp_path, node_keys, chunk):
    log = SecureLog(tmp_path / "logstore", node_keys.signing, node_keys.aes_key)
    for _ in range(5):
        log.append(chunk, [], [])
    assert log.verify().ok


def test_tampered_audio_detected(tmp_path, node_keys, chunk):
    log = SecureLog(tmp_path / "logstore", node_keys.signing, node_keys.aes_key)
    log.append(chunk, [], [])
    blobs = sorted((tmp_path / "logstore").glob("*.blob"))
    data = bytearray(blobs[0].read_bytes())
    data[0] ^= 0xFF
    blobs[0].write_bytes(data)
    res = log.verify()
    assert not res.ok and res.first_broken_seq == 0


def test_encrypted_at_rest(tmp_path, node_keys, chunk):
    log = SecureLog(tmp_path / "logstore", node_keys.signing, node_keys.aes_key)
    log.append(chunk, [], [])
    blobs = sorted((tmp_path / "logstore").glob("*.blob"))
    assert chunk.pcm not in blobs[0].read_bytes()  # ciphertext, not plaintext PCM
