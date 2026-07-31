export type BookEventEnvelope<TType extends string = string> = {
	index: number;
	type: TType;
};

export type RgsBalance = {
	amount: number;
	currency: string;
};

export type RgsRound<TEvent extends BookEventEnvelope = BookEventEnvelope> = {
	id: string | number;
	amount: number;
	active: boolean;
	mode: string;
	payoutMultiplier: number;
	state: TEvent[];
	event?: number | null;
};

export type RgsPlayResponse<TEvent extends BookEventEnvelope = BookEventEnvelope> = {
	balance: RgsBalance;
	round: RgsRound<TEvent>;
};
