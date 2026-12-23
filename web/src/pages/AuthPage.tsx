import React, { useEffect, useRef, useState } from "react";
import { useForm } from "react-hook-form";
import type { LoginData } from "../types/Auth";
import { getRandomInt } from "../utils/getRandomInt";

import Cloud1Svg from "../assets/clouds/cloud1.svg";
import Cloud2Svg from "../assets/clouds/cloud2.svg";
import Cloud3Svg from "../assets/clouds/cloud3.svg";
import FeatherSvg from "../assets/feather.svg";
import AnimatedBird from "../components/decor/AnimatedBird";

import Input from "../components/Input";
import AuthPageStyles from "../styles/pages/AuthPage.module.scss";
import styles from "../styles/styles.module.scss";

const Feather: React.FC = (props: Omit<React.ComponentProps<"img">, "src">) => {
    return <img {...props} src={FeatherSvg} draggable={false} alt="Feather" />;
};

const Cloud: React.FC = (props: Omit<React.ComponentProps<"img">, "src">) => {
    const cloudRef = useRef(null);

    useEffect(() => {
        const el: HTMLElement | null = cloudRef.current;
        if (!el) return;

        let frameId: number;
        const startTime = performance.now();
        const phase = Math.random() * Math.PI * 2;

        const animate = (now: number) => {
            const t = (now - startTime) / 1000 + phase;

            const x = Math.sin(t * 0.6) * 10 + Math.sin(t * 0.23) * 20;
            const y = Math.cos(t * 0.45) * 8 + Math.sin(t * 0.19) * 20;

            (el as HTMLElement).style.translate =
                `${x.toFixed(2)}px ${y.toFixed(2)}px`;
            frameId = requestAnimationFrame(animate);
        };

        frameId = requestAnimationFrame(animate);
        return () => cancelAnimationFrame(frameId);
    }, [cloudRef]);

    return <img {...props} draggable={false} ref={cloudRef} alt="Cloud" />;
};

const AuthPage: React.FC = () => {
    const [authType, setAuthType] = useState("reg");
    const bird = useRef(null);
    const [coords, setCoords] = useState<{ x: number; y: number } | null>(null);
    const {
        handleSubmit,
        register,
        formState: { errors },
    } = useForm();

    useEffect(() => {
        if (coords) return;

        const spawnInterval = setInterval(() => {
            if (!bird?.current) return;

            const chance = getRandomInt(100);
            if (chance < 20) {
                const boundingRect = (
                    bird.current as HTMLElement
                ).getBoundingClientRect();
                const x = boundingRect.left + boundingRect.width / 2;
                const y = boundingRect.top + boundingRect.height / 2;

                if (x >= 0 && x <= window.innerWidth) {
                    setCoords({ x, y });
                }
            }
        }, 1000);

        return () => clearInterval(spawnInterval);
    }, [coords]);

    useEffect(() => {
        if (!coords) return;

        const fallInterval = setInterval(() => {
            setCoords((prev) => {
                if (!prev) return null;
                if (prev.y > window.innerHeight + 100) {
                    return null;
                }
                return { x: prev.x, y: prev.y + 3 };
            });
        }, 16);

        return () => clearInterval(fallInterval);
    }, [Boolean(coords)]);

    const processData = (data: LoginData) => {
        console.log(data);
    };

    useEffect(() => {
        console.log(errors);
    }, [errors]);

    return (
        <div className={AuthPageStyles["auth-wrapper"]}>
            <div
                className={`${AuthPageStyles["auth-modal"]} ${styles["slide-up"]}`}
            >
                {authType == "reg" ? (
                    <>
                        <h2>Реєстрація</h2>
                        <form onSubmit={handleSubmit(processData)}>
                            <div className={AuthPageStyles["input-wrapper"]}>
                                <Input
                                    {...register("login", {
                                        required: true,
                                    })}
                                    placeholder="Логін"
                                    type="text"
                                />
                                <Input
                                    {...register("email", {
                                        required: true,
                                    })}
                                    placeholder="Електронна пошта"
                                    type="text"
                                />
                                <Input
                                    {...register("password", {
                                        required: true,
                                    })}
                                    placeholder="Пароль"
                                    type="password"
                                />
                                <Input
                                    {...register("password_repeat", {
                                        required: true,
                                    })}
                                    placeholder="Повторити пароль"
                                    type="password"
                                />
                            </div>

                            <button onSubmit={(e) => e.preventDefault()}>
                                Зареєструватися
                            </button>
                        </form>

                        <p>
                            Вже маєте обліковий запис?{" "}
                            <span onClick={() => setAuthType("login")}>
                                Увійдіть
                            </span>
                        </p>
                    </>
                ) : (
                    <>
                        <h2>Вхід</h2>
                        <form onSubmit={handleSubmit(processData)}>
                            <div className={AuthPageStyles["input-wrapper"]}>
                                {/* <input
                                    {...register("login", { required: true })}
                                    placeholder="Логін"
                                    type="text"
                                    autoComplete="username"
                                /> */}
                                <Input
                                    {...register("login", { required: true })}
                                    placeholder="Логін"
                                    type="text"
                                    autoComplete="username"
                                />
                                {/* <input
                                    {...register("password", {
                                        required: true,
                                    })}
                                    placeholder="Пароль"
                                    type="password"
                                /> */}
                                <Input
                                    {...register("password", {
                                        required: true,
                                    })}
                                    placeholder="Пароль"
                                    type="password"
                                    autoComplete="password"
                                />
                            </div>

                            <button onSubmit={(e) => e.preventDefault()}>
                                Увійти
                            </button>
                        </form>
                        <p>
                            Ще не маєте облікового запису?{" "}
                            <span onClick={() => setAuthType("reg")}>
                                Зареєструйтесь
                            </span>
                        </p>
                    </>
                )}
            </div>
            <AnimatedBird className={AuthPageStyles["bird"]} ref={bird} />
            <Cloud src={Cloud1Svg} className={AuthPageStyles["cloud"]} />
            <Cloud src={Cloud2Svg} className={AuthPageStyles["cloud"]} />
            <Cloud src={Cloud3Svg} className={AuthPageStyles["cloud"]} />
            <Cloud src={Cloud1Svg} className={AuthPageStyles["cloud"]} />
            <Cloud src={Cloud2Svg} className={AuthPageStyles["cloud"]} />
            {coords && (
                <Feather
                    className={AuthPageStyles["feather"]}
                    style={{
                        position: "fixed",
                        left: `${coords.x}px`,
                        top: `${coords.y}px`,
                    }}
                />
            )}
        </div>
    );
};

export default AuthPage;
