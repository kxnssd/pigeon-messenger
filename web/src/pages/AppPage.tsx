import { useState } from "react";
import AppChat from "../components/AppChat";

import type { ChatInfo } from "../types/AppChatInfo";

import AppChatStyles from "../styles/components/AppChat.module.scss";
import AppPageStyles from "../styles/pages/AppPage.module.scss";

const chats: ChatInfo[] = [
    {
        id: 1,
        avatar: "https://i.pinimg.com/736x/ca/7a/07/ca7a073c4a75b3f421d84b8c6ac1ef52.jpg",
        name: "User1",
        lastMessage: {
            message_id: 228,
            author_id: 1,
            content: "Hi Whats up! Im really into this rn...",
        },
        status: "ONLINE",
    },
    {
        id: 2,
        avatar: "https://i.pinimg.com/736x/0c/05/7d/0c057db040eb891f70d9e630551d6628.jpg",
        name: "User2",
        lastMessage: {
            message_id: 222,
            author_id: 2,
            content: "Nah Id win",
        },
        status: "OFFLINE",
    },
];

const AppPage = () => {
    const [activeChat, setActiveChat] = useState<number | null>(null);

    return (
        <div className={AppPageStyles["app-wrapper"]}>
            <div className={AppPageStyles["app-inner"]}>
                <div className={AppPageStyles["app-sidepanel"]}>
                    <div className={AppPageStyles["app-chats"]}>
                        {chats && chats.length > 0 ? (
                            chats.map((chat: ChatInfo) => (
                                <AppChat
                                    key={chat.id}
                                    className={
                                        activeChat != null &&
                                        activeChat == chat.id
                                            ? AppChatStyles["active"]
                                            : ""
                                    }
                                    onClick={() => setActiveChat(chat.id)}
                                    chatInfo={chat}
                                />
                            ))
                        ) : (
                            <></>
                        )}
                    </div>
                </div>
                <div className={AppPageStyles["app-current"]}>
                    <div className={AppPageStyles["app-user"]}></div>
                    <div className={AppPageStyles["app-current-chat"]}></div>
                </div>
            </div>
        </div>
    );
};

export default AppPage;
