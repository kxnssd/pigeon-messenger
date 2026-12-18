export const genKeyPair = async (): Promise<CryptoKeyPair> => {
    try {
        return await globalThis.crypto.subtle.generateKey(
            {
                name: "ECDH",
                namedCurve: "P-384"
            },
            false,
            ["deriveKey"]
        );
    } catch (err) {
        console.log("Failed to generate key pair: ", err);
        throw new Error("Failed to generate key pair")
    }
}

export const deriveSharedKey = async (privateKey: CryptoKey, publicKey: CryptoKey): Promise<CryptoKey> => {
    try {
        return await globalThis.crypto.subtle.deriveKey(
            {
                name: "ECDH",
                public: publicKey
            },
            privateKey,
            {
                name: "AES-GCM",
                length: 256
            },
            false,
            ["encrypt", "decrypt"]
        );
    } catch (err) {
        console.log("Failed to derive shared key: ", err)
        throw new Error("Failed to derive shared key")
    }
}

export const encryptMessage = async (sharedKey: CryptoKey, initVector: Uint8Array, plaintext: string): Promise<ArrayBuffer> => {
    try {
        let enc = new TextEncoder();
        let encodedMsg = enc.encode(plaintext);

        return await globalThis.crypto.subtle.encrypt(
            {
                name: "AES-GCM",
                iv: new Uint8Array(initVector)
            },
            sharedKey,
            encodedMsg
        );
    } catch (err) {
        console.log("Encryption failed: ", err);
        throw new Error("Failed to encrypt message");
    }
}

export const decryptMessage = async (sharedKey: CryptoKey, initVector: Uint8Array, ciphertext: ArrayBuffer): Promise<string> => {
    try {
        let decryptedMsg = await globalThis.crypto.subtle.decrypt(
            {
                name: "AES-GCM",
                iv: new Uint8Array(initVector)
            },
            sharedKey,
            ciphertext
        );

        let dec = new TextDecoder();
        return dec.decode(decryptedMsg);
    } catch (err) {
        console.log("Decryption failed: ", err);
        throw new Error("Failed to decrypt message");
    }
}