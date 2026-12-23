import type React from "react";
import { useEffect, useRef, useState } from "react";

import InputStyles from "../styles/components/Input.module.scss";

import EyeClosed from "../assets/eye/eye_closed.svg";
import EyeOpened from "../assets/eye/eye_opened.svg";
import EyeOpening1 from "../assets/eye/eye_opening_1.svg";
import EyeOpening2 from "../assets/eye/eye_opening_2.svg";
import EyeOpening3 from "../assets/eye/eye_opening_3.svg";

const frames = [EyeClosed, EyeOpening1, EyeOpening2, EyeOpening3, EyeOpened];
const fps = 15;

type EyeProps = {
    active: boolean;
};

const Eye = ({ active }: EyeProps) => {
    const [frameIndex, setFrameIndex] = useState(0);

    useEffect(() => {
        const targetIndex = active ? frames.length - 1 : 0;
        if (frameIndex === targetIndex) return;

        const timer = setTimeout(() => {
            setFrameIndex((prev) => (prev < targetIndex ? prev + 1 : prev - 1));
        }, 1000 / fps);

        return () => clearTimeout(timer);
    }, [active, frameIndex]);

    return (
        <img
            src={frames[frameIndex]}
            alt={active ? "Приховати пароль" : "Показати пароль"}
        />
    );
};

const Input = (props: Omit<React.ComponentProps<"input">, "">) => {
    const inputRef = useRef(null);
    const [active, setActive] = useState(false);

    useEffect(() => {
        if (!inputRef.current) return;

        if (props.type == "password") {
            // (inputRef.current as HTMLElement);
        }
    }, [inputRef]);

    return (
        <>
            {props?.type != "password" ? (
                <input
                    className={InputStyles["input"]}
                    ref={inputRef}
                    {...props}
                />
            ) : (
                <div className={InputStyles["input-wrapper"]}>
                    <input
                        className={InputStyles["input"]}
                        ref={inputRef}
                        {...props}
                        type={active ? "text" : "password"}
                    />
                    <div
                        onClick={() => setActive((prev) => !prev)}
                        className={InputStyles["input-eye"]}
                    >
                        <Eye active={active} />
                    </div>
                </div>
            )}
        </>
    );
};

export default Input;
