import { describe, it, expect } from "vitest";
import {
  genKeyPair,
  deriveSharedKey,
  encryptMessage,
  decryptMessage,
} from "./cipher";

describe("cipher helpers", () => {
  it("encrypts and decrypts between two derived shared keys", async () => {
    const alice = await genKeyPair();
    const bob = await genKeyPair();

    const aliceKey = await deriveSharedKey(alice.privateKey, bob.publicKey);
    const bobKey = await deriveSharedKey(bob.privateKey, alice.publicKey);
    const iv = globalThis.crypto.getRandomValues(new Uint8Array(12));

    const ciphertext = await encryptMessage(aliceKey, iv, "meet at 19:00 🔐");
    const plaintext = await decryptMessage(bobKey, iv, ciphertext);

    expect(plaintext).toBe("meet at 19:00 🔐");
  });

  it("marks private and shared keys as non-extractable", async () => {
    const alice = await genKeyPair();
    const bob = await genKeyPair();
    const shared = await deriveSharedKey(alice.privateKey, bob.publicKey);

    expect(alice.privateKey.extractable).toBe(false);
    expect(shared.extractable).toBe(false);
  });

  it("rejects tampered ciphertext", async () => {
    const alice = await genKeyPair();
    const bob = await genKeyPair();
    const aliceKey = await deriveSharedKey(alice.privateKey, bob.publicKey);
    const bobKey = await deriveSharedKey(bob.privateKey, alice.publicKey);
    const iv = globalThis.crypto.getRandomValues(new Uint8Array(12));

    const ciphertext = await encryptMessage(aliceKey, iv, "secret");
    const tampered = new Uint8Array(ciphertext.slice(0));
    tampered[0] ^= 0x01; // flip 1 bit

    await expect(
      decryptMessage(bobKey, iv, tampered.buffer)
    ).rejects.toThrow("Failed to decrypt message");
  });

  it("rejects decryption with a different key or IV", async () => {
    const alice = await genKeyPair();
    const bob = await genKeyPair();
    const carol = await genKeyPair();

    const aliceKey = await deriveSharedKey(alice.privateKey, bob.publicKey);
    const carolKey = await deriveSharedKey(carol.privateKey, alice.publicKey);
    const iv = globalThis.crypto.getRandomValues(new Uint8Array(12));
    const wrongIv = globalThis.crypto.getRandomValues(new Uint8Array(12));

    const ciphertext = await encryptMessage(aliceKey, iv, "secret");

    await expect(decryptMessage(carolKey, iv, ciphertext)).rejects.toThrow();
    await expect(decryptMessage(aliceKey, wrongIv, ciphertext)).rejects.toThrow();
  });
});
