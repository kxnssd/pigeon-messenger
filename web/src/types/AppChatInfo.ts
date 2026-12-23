type Status = "OFFLINE" | "ONLINE" | "TYPING" | "AUDIO" | "VIDEO";

export type LastMessage = {
    message_id: number;
    author_id: number;
    content: string;
};

export type ChatInfo = {
    id: number;
    avatar: string;
    name: string;
    lastMessage: LastMessage;
    status: Status;
};
