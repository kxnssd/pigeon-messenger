import type { ChatInfo } from "../types/AppChatInfo";

import type React from "react";
import AppChatStyles from "../styles/components/AppChat.module.scss";

type AppChatProps = React.ComponentProps<"div"> & {
    chatInfo: ChatInfo;
};

const AppChat = ({ chatInfo, className, ...props }: AppChatProps) => {
    return (
        <div
            {...props}
            className={`${AppChatStyles["app-chat"]} ${className ?? ""}`.trim()}
        >
            <div className={AppChatStyles["app-chat-avatar-container"]}>
                <img
                    className={AppChatStyles["app-chat-avatar"]}
                    src={chatInfo.avatar}
                    alt={`${chatInfo.name} avatar`}
                />
                <span></span>
                {/* status */}
            </div>
            <div className={AppChatStyles["app-chat-info"]}>
                <p>{chatInfo.name}</p>

                <p>
                    {chatInfo.name}: {chatInfo.lastMessage.content}
                </p>
            </div>
        </div>
    );
};

export default AppChat;
