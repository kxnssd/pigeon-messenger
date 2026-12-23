import React, { useEffect, useState } from "react";

import Frame1 from "../../assets/bird/Frame1.svg";
import Frame2 from "../../assets/bird/Frame2.svg";
import Frame3 from "../../assets/bird/Frame3.svg";
import Frame4 from "../../assets/bird/Frame4.svg";
import Frame5 from "../../assets/bird/Frame5.svg";
import Frame6 from "../../assets/bird/Frame6.svg";

const FRAMES = [Frame1, Frame2, Frame3, Frame4, Frame5, Frame6];

type AnimatedBirdProps = Omit<React.ComponentProps<"img">, "src">;

const AnimatedBird = (props: AnimatedBirdProps) => {
    const [birdFrame, setBirdFrame] = useState(0);
    const fps = 6;
    const duration = 1000 / fps;

    useEffect(() => {
        const timer = setTimeout(() => {
            setBirdFrame((prev) => (prev + 1) % FRAMES.length);
        }, duration);

        return () => clearTimeout(timer);
    }, [birdFrame]);

    return (
        <img
            {...props}
            draggable={false}
            src={FRAMES[birdFrame]}
            alt="Animated bird"
        />
    );
};

export default AnimatedBird;
