# When the Chat Goes Quiet: An Agent for Grocery Substitutions

*A design case study.*

---

## Section 1: The problem

I order groceries on Instacart most weeks. It is usually a last-minute thing, and the one item I cannot afford to miss is milk, because my daughter needs it in the middle of the night. Not having it is not an option. I am also particular about a few things. A specific organic whole milk. A certain cheese. Organic green peas, not the regular ones. The brand, the organic part, and simply not missing the item are the whole reason I place the order.

Here is what happens more often than you would think. The shopper gets to the store and my milk is not on the shelf. If I am at my phone, there is no problem. A chat opens, they ask, I tell them which milk to grab instead, and we move on. The system works because I am in the loop at the exact moment the decision has to be made.

The trouble is that moment does not wait for me. Some evenings I place the order and then go help my daughter fall asleep. My phone is in the other room. The shopper messages me about the milk and I never see it. Now they have two options, and both are bad. They pick whatever they think is close, and I come back to a milk I would never buy. Or they follow the "refund if unavailable" default and remove it, and now there is no milk at all at midnight, which was the whole reason I ordered.

The gap is small and specific. It is the chat that only works when I am holding my phone. When I am not, the decision falls to a shopper who does not know why I bought the item, or to a blunt default that either guesses or gives up.

This is not just my problem. Items go out of stock on a real share of grocery orders, and a bad substitution is one of the most common complaints in delivery. And the feeling I have about my milk is not unusual. Shoppers tend to guard a few specific items: happy to accept a swap on paper towels or a can of beans, but not on the fresh, health, or baby items they count on. Almost everyone has a milk, some item where a stand-in is not welcome. So an empty shelf that forces a real decision is not a rare event. When it happens, three people lose.

The customer does not get what the cart was for. In my case that is a child without milk at night, which is the kind of miss that makes someone stop trusting the service.

The shopper loses time waiting on a reply that never comes, which slows the rest of their trip, and a wrong pick risks a lower rating and a smaller tip on an order they did nothing wrong on.

The platform carries the biggest cost, and it is the easiest one to overlook. A refund is not just one lost item. Grocery margins are thin, so a refund eats straight into an already small profit on the order. The bigger loss is quieter. Grocery delivery is a habit business that runs on people reordering close to the same cart week after week. A customer who gets burned on the item they cared about most does not file a complaint and move on. They drift to another service, and the platform loses not one order but the whole stream of future ones. On top of that, every substitution chat that stalls because the customer is unreachable holds the shopper up, which lowers how many orders they finish in an hour. So the same small gap shows up twice on the platform's books, once as refunds and churn, and again as lost shopper throughput.

A problem that costs all three sides of a marketplace, and costs the platform in more than one place, is worth a serious look.

> **Behind the decision: why there are no scary statistics in this section.** I wanted a number here. Something like "X percent of grocery orders have an item go out of stock," because it would make the problem feel bigger than one mom and her milk. When I went looking, the clean-sounding figures all traced back to surveys from 2021 and 2022, quietly re-dated by blogs that wanted them to sound current. Instacart has changed enormously since then, so a 2022 shopper survey is not evidence about 2026, it is decoration. I would rather tell you plainly that stockouts and bad substitutions are common, which they clearly are, than hand you a precise-looking figure I cannot actually stand behind. A number I have to fudge would cost me more credibility than the vague sentence ever saves.

---

## Section 2: The obvious answer, and why it is not enough

The obvious reaction to my complaint is that Instacart already solved this. That is a fair challenge, and the honest answer is that they have done a lot. So let me lay out what actually exists before I claim any gap.

For every item, I can set what happens if it is unavailable: find the best match, pick a specific replacement myself, or do not replace and refund. My choices are saved and reused on the next order. Behind that, Instacart runs a real machine learning system for replacements, not a lookup table. It narrows the catalog to a set of candidates, then ranks them with a neural network trained on which replacements customers actually approved, reading product names as text embeddings along with brand, size, aisle, and dietary flags like organic. By their own account, more than 95 percent of the replacements shoppers pick are already inside that candidate set. On top of that, a newer flow has the shopper scan the available options and get a suggestion for which to pick or whether to refund, with the customer auto-notified to approve or swap. Shoppers who follow the suggestion even get rating protection.

This is not an unsolved problem. It is a well-built system for one specific question: what is the closest acceptable product to the one that is missing. And it answers that question well.

But look closely at where that intelligence stops. Instacart does remember something about me. When I pick a replacement for a specific item, they save it and reuse it next time. That is real, but it is a static, per-item memory, and it only covers the items I thought to set up in advance. For everything else, the suggestions come from the replacement model they describe in their own engineering writeup, and that model is product-to-product similarity trained on which replacements customers approved in aggregate. In their own words, it does not take individual purchase history or the intent behind a purchase as inputs. It knows that many people accept brand Y when brand X is out. It does not know that this milk is the entire reason my order exists, or that I will not accept a non-organic version, or that the cheese in the same cart is one I would rather skip than swap. Their newer flow does suggest whether to refund or replace, but that call follows my preset preference, not any reading of the situation, and holding an item to decide later is not offered at all. And nothing in their published material points to the system weighing one item against another across my whole cart.

For as long as I am reachable, none of that matters, because the chat fills in my intent in the moment. The catch is that every part of the system that captures intent, the chat and the approve-or-decline prompt, assumes I am there to answer. When the original is gone, my saved replacements are gone too, and I have stepped away, the system is left with only two moves. It can guess, and hand me a best-match milk I never vetted, which for me might not even be organic. Or it can give up and refund, and leave me with no milk. One path guesses, the other quits, and neither one knows what I actually wanted.

So the gap is narrow, and it sits in the seam of a strong system. It is not "find a better product," because that is handled. It is "decide, on an absent customer's behalf, whether to substitute, refund, or hold this specific item, using that customer's own intent and the priorities across their cart, and back off when unsure." That is a different job from the one Instacart's model was built to do, and it is the job the next section takes up.

---

## Section 3: The options

Before weighing anything, let me name the job precisely, because the options only make sense against it. When the original is out, my saved replacement does not apply, and I am not answering my phone, something has to decide one of three things: substitute with a specific product, refund the item, or hold it for me to confirm at the door. That is the decision. Here are the four ways I considered getting it made. Three of them already run in production somewhere, which is the useful part: I am not guessing at what these approaches do, I can point at who ships them.

**Option A: Do nothing new. Lean harder on the existing defaults.**
Push customers to set a replacement preference on every item, and let the shopper's judgment plus the current refund-or-replace prompt carry the rest. This is not hypothetical. It is roughly what DoorDash does today, where an unavailable item often defaults to a refund and the customer comes back to a missing piece of dinner.
- Pro: zero build. Uses what is already there.
- Con: it fails in exactly my case. I cannot pre-set a preference for every item on every order, the milk I care about is the one I forgot to configure, and once I step away the shopper is back to guessing or refunding. This is the status quo that created the problem.

**Option B: Better preference UX.**
Make the per-item setup so fast and smart that customers actually use it, then notify the customer of any substitution before the order arrives so they can review it. This is close to what Amazon Fresh does: closest-match replacement, then an email or text before delivery with a window to react.
- Pro: real improvement, low risk, fully inside the current model.
- Con: it still assumes I check my phone in time. It is a form I fill out in advance plus a notification I have to catch. It cannot read why I bought the item or how it ranks against the rest of my cart, and it does nothing in the moment the shelf is empty and I am unreachable. It lowers how often the gap is hit. It does not close it.

**Option C: A stronger matching model.**
Improve the product-to-product recommender so its top pick is even more likely to be the one I would have chosen: better embeddings, richer catalog data, more signals. Instacart is actively investing here. Their November 2025 Catalog Engine is built to enrich product data so AI can, in their words, interpret consumer intent, with the example of reading "healthy breakfast cereal for kids" as low-sugar and whole-grain even when those words are not in the description.
- Pro: a direct attack on match quality, and it clearly works. Instacart already reports that more than 95 percent of the replacements shoppers pick sit inside the model's candidate set.
- Con: it answers a different question. "Consumer intent" here means understanding what a product is, so it can be matched to a need. It does not decide whether I want a substitute at all, when I would rather have nothing than the wrong thing, or how this item ranks against others in my cart. A more accurate closest-match still hands me a non-organic milk if closest-match was the wrong move for this item. A better answer to the wrong question does not help me.

**Option D (chosen): An intent-aware agent that sits on top of the existing recommender.**
For an absent customer, an agent reads that customer's own intent for the missing item (from purchase history, item notes, and cart context), takes the recommender's existing candidate set as its shortlist, and decides one of three things: substitute with a named candidate, refund, or hold for confirmation. When its confidence is low, it backs off toward the customer's safest option rather than forcing a call.
- Pro: it attacks the actual gap. It reuses Instacart's recommender instead of trying to out-model it, it can weigh one item against the whole cart, and it can choose hold or refund as a real decision rather than a static default.
- Con: it acts on the customer's behalf without a live confirmation, which is a trust and liability question I have to answer head-on. It leans on data (history, intent signals) that is thin for new customers. It is the hardest of the four to get right. Sections 6 and 8 are where I pay that bill.

Nobody I could find ships Option D. The closest anyone comes to caring about individual intent at the moment of substitution is Walmart, and their answer is a human, not a model: a "Permanent Shopper" who works the same customers often enough to learn them. That is a real solution, and it is worth noticing that the one player closest to this problem solved it with a relationship, not software. Option D is the attempt to get some of that judgment without needing the same person to shop your order every week.

| Option | Closes the gap? | Who ships it today | Main risk |
|---|---|---|---|
| A. Lean on defaults | No | DoorDash (refund default) | Same failure as today |
| B. Better preference UX | Reduces, not closes | Amazon Fresh (notify before delivery) | Still pre-set, still needs me reachable |
| C. Stronger matching | No (wrong question) | Instacart (recommender, Catalog Engine) | A better answer to a question I am not asking |
| D. Intent-aware agent | Yes | No one (Walmart uses a human) | Acting without live confirmation (trust) |

---

## Section 4: The decision, and the reasoning

The choice is Option D, and the reason is that Sections 1 through 3 rule out everything else.

Section 1 showed the failure is not a bad match. It is a decision made while I am not there: substitute, refund, or hold. A thing that only picks a closer product does not make that decision, so Option C is aimed at the wrong target, however well it is built. Section 2 showed why the strong system already in place cannot make the call either: it is product-side by design, and it does not read why I bought the item or how it ranks against my cart. So the fix has to add the one input the current system leaves out, which is my own intent. That rules out A and B, because both are either a static default or a form I set in advance, and neither reads intent in the moment. Section 3 showed that B still assumes I check my phone in time, and that the only player treating the customer as an individual at the moment of substitution, Walmart, does it with a human. Option D is the attempt to get some of that human judgment in software, for the case where nobody is reaching me.

> **Behind the decision: why I built on their model instead of a better one.** The obvious move, and the one I reached for first, was to make the matching smarter. Build a better model, return a better product. It is the reflex every engineer has: the system is failing, so improve the system.
>
> I stopped when I looked at their own number. Instacart says more than 95 percent of the replacements a shopper picks are already sitting in their model's shortlist. Read that again. The right product is almost always already on the list. So matching is not the broken part. If I poured months into a slightly better model, I would be sharpening a knife that is already sharp, and my milk would still be wrong at midnight, because the problem was never that the list is bad. The problem is that nobody chose from it the way I would have.
>
> That flipped the whole thing for me. The weak-looking option, sit on top of their model and use its list, is actually the strong one. Beating Instacart at matching is hard, unnecessary, and beside the point. Adding the one thing their list does not carry, my intent, is the entire job. So I chose to do less to the part that already works, so I could do the part that does not exist yet.

There is evidence behind this, not only intuition. In a study with a European online grocer, personalized, context-aware substitution suggestions raised the acceptance rate by 26 to 32 percent over the retailer's existing model, and the biggest gains came from customers with the least purchase history (Laporte, Jagabathula, and Corsten). In plain terms: acceptance rate is how often the customer keeps the substitute instead of rejecting it, and adding the personal-context layer the current system lacks measurably raised it, most of all for the customers a product-only model serves worst. That is the exact layer this design adds.

So the decision is narrow, and I want to scope it tightly so it is not mistaken for something bigger.

What it is: a decision layer that runs only when three things are all true. The original is out, no saved preference resolves it, and I am not reachable. In that spot, an agent reads my intent for the missing item from my purchase history, any note I left, and the rest of my cart, takes Instacart's existing candidate set as its shortlist, and returns one of four calls: substitute with a named item, refund, hold the item for me to confirm at the door, or source the exact item from another store nearby.

What it is not. It does not replace the chat when I am reachable, because the chat already works then. It does not replace the recommender, it sits on top of it and uses its candidates. It does not try to match products better than the model that already does that well. It is a decision, not a match.

How the agent reads intent is worth a sentence, because "it knows what I care about" is easy to claim and easy to doubt. It never needs certainty, only a decent guess and the willingness to abstain when the guess is weak. It leans on three things, strongest first: what I already told it (my saved per-item setting, any note like "only this brand," or a must-have flag at checkout), how I actually behave (an item I rebuy every single order is a staple, and one I have refused substitutes for before is non-negotiable out loud), and weak category priors (milk, formula, and medication are structurally more must-have than candy). For a brand-new customer it has only the first and third, so it stays conservative until the accept-or-refute loop teaches it who I am.

The fourth call, source elsewhere, needs a word, because it is the only one that actually solves a high-intent miss. A refund makes me whole on money and still leaves me without milk at midnight, which was the whole point of the order. Sourcing the exact brand from another store is the one action that keeps the promise "you will not miss what you care about." It is not for every item. The agent offers it only when the intent is high enough that I would gladly pay a real premium for the real thing, and it stays away from it for anything discretionary. I want to be honest that this action is the hardest to execute. Instacart today shops one store per order, so a second-store pickup means a real second trip and the cost that comes with it, which is a genuine premium and not a token fee, plus live inventory across nearby stores that the current model does not expose. The intelligence side handles it cleanly, the agent simply treats it as one more option and knows when it is worth it. The plumbing behind it is a platform question, and Section 8 is where I account for that.

> **Behind the decision: why I kept "source elsewhere" in, even though I cannot build it.** The honest thing looked like dropping this action. It is the one I cannot show working, it costs real money, and it needs live inventory across stores that I do not have. Every practical reason says cut it. I kept it for one reason: it is the only action that actually keeps the promise. A refund gives me my money back and still leaves me with no milk at midnight, which was the entire point of the order. Substitute, refund, and hold all just manage the miss. Only going to get the real thing undoes it. So I left it in and labeled it plainly as the hardest to fulfill, because a design that quietly drops the one action that solves the problem, only because it is inconvenient, is not being honest about what "solved" means.

A few parts of the design carry most of the weight. The first is that hold is a real option, not just substitute or refund. Holding buys time: the agent can defer the call to the moment I am at the door, which is often the cheapest way to avoid both a bad guess and a needless refund. Nothing in the current flow offers it. The second is that the agent abstains when it is unsure. Low confidence does not mean guess, it means fall back to my safest stated option for that item. An agent that knows when not to act is worth more here than one that always has an answer, because the whole problem started with a system that would rather guess or quit than admit it did not know what I wanted.

> **Behind the decision: why "hold" earns its place.** For a while I only had two actions, substitute or refund, because that is the frame Instacart already uses. Then I noticed both of them force a guess at the worst possible moment, the one where the shelf is empty and I am not answering. Substitute guesses that I want something. Refund guesses that I want nothing. But there is a third answer that needs no guess at all: wait. Park the item and ask me when I am at the door, when I am reachable again anyway. It is almost free, it avoids both a bad buy and a needless refund, and nothing in the current flow offers it. Adding hold was the moment the design stopped being "pick better" and became "decide better," which is the whole thesis of the piece.

One more reason drives the choice, and it is practical. This engine is a language model I prompt, not a model I have to train. It reads free-text notes, history, and cart context together, produces a decision with a short reason attached, and can say it is unsure. That means I can build a real, running slice of it without a training set, which matters for a design piece and matters more when the budget is close to zero.

> **Behind the decision: why this is a prompt, not a trained model.** By reflex I assumed this needed a model I train on labeled substitution data, and that assumption nearly killed the project before it started. Training means a dataset I do not have, weeks of work, and real cost, all before I could show a single decision. Then I asked what the engine actually does: it reads a note, some history, and a cart, weighs them, and returns a decision with a reason and a confidence. That is judgment over messy text, which is exactly what a general model already does well, with no training required. So the engine is a prompt, not a trained model. That single choice is the difference between a project I can stand up for almost nothing and one I could never afford to finish. Cheap was not a compromise here. It was the design working.

The third weight-bearing piece is what happens after the agent acts, and it is the answer to the obvious worry that the agent is spending my money without asking. Whenever the agent commits to a substitute or a sourced item, I get to accept or refute it once I am back. If I refute, I am refunded and I keep or discard the item, on the company. My downside is capped at zero. The company carries the cost of a wrong call, and in return it gets two things: my trust stays intact, and every decision becomes a labeled example of whether the agent chose well. The agent earns wider autonomy only as its accept rate climbs. This backstop is also where the design is most exposed, because a money-back guarantee can be gamed and can pollute the very signal it produces. That is the hardest objection to the whole idea, and Section 6 takes it head-on rather than hiding it.

---

## Section 5: How I would build it

If I were wiring this up, it is simpler than it sounds. The agent is one model call, with a few things it is allowed to look up and a few it is allowed to do.

Before it decides, it reads a short brief: what item is missing, what I have told it about that item (a note, a saved setting, whether I rebuy it every order), what else is in my cart, and the list of replacements Instacart's own model already suggests, with prices. It does not dig through my whole account. It gets a small summary and works from that.

Then it does one of four things: swap in a specific replacement, refund, hold the item for me to confirm at the door, or send someone to another store for the real thing. Whatever it picks, I get a receipt I can accept or reject later.

The guardrails matter more than the actions. It can only choose from Instacart's own suggested list, never something it invented. It cannot pick a replacement that costs much more than the original, so it cannot quietly upgrade me. It will not touch alcohol, pharmacy, or anything paid with food stamps, it can only refund or hold those. And there is a cap on how much it can spend on its own before a person steps in.

That first guardrail raises a fair question: if the agent can only pick from the same list the shopper can see, why do we need the agent at all? Because the list is the menu, not the decision. Instacart's model produces a shortlist of products that are plausibly close to the missing one: these five milks are similar to your milk. The shopper sees that same list. But the shopper does not know why I bought it. They do not know this milk is the whole reason the order exists, that I will not accept a non-organic version, or that the cheese two lines down is one I would rather skip than have swapped. So the shopper picks the generically closest item and hopes, and that guessing is what started this whole problem. The agent's job is not to make the list. It is to choose from the list using my intent, or to decide the honest answer is not on the list at all. The shopper answers "which of these is closest to the missing product." The agent answers "given who this customer is and what this item means to them, do I pick one of these, refund, hold, or go get the real thing." The shopper can only see products. The agent sees products plus me. The list keeps it safe from inventing something wrong. Choosing the right one from it, for this customer, is the part the shopper cannot do when I am not there to ask.

If it is unsure, or the model errors, it does not guess. It falls back to whatever I already set for that item, which is what happens today. So the worst case is the system I already have, never worse.

And on speed: when the shopper is standing at the shelf waiting, the answer has to come in a few seconds. This is one quick call, so it is cheap. The hold path can take its time, because it waits for me anyway.

**There is still a human at the shelf.** Worth saying plainly, because it is easy to picture the agent acting alone: it does not. The shopper is standing right there, holding the item, and they are the one who physically makes the pick. That makes them a second, human check on the agent's call. The shopper cannot read why I bought the item, which is the whole gap the agent exists to fill, but they can catch a pick that is obviously wrong, a lactose-free milk dropped into a cart full of regular dairy, and override it on the spot. The agent removes the guessing. It does not remove the person best placed to catch a clear mistake. So the autonomous decision still passes through a human hand before it becomes a real substitution.

**Why one decision, not a roaming agent.** It is tempting to build this as a more autonomous agent, one that goes and fetches each piece of information itself, tool by tool, before deciding. It looks more impressive. For this job it would be the wrong call, and knowing why is most of the design. This decision runs on a hot path, millions of times a day, while a shopper waits in an aisle. So a few plain things matter more than looking clever. It has to be fast, and every extra round trip to the model adds seconds. It has to be cheap at scale, where a few extra cents a call becomes real money across millions of orders. It has to be predictable and easy to audit, because it moves money and touches someone's groceries, so I want the same inputs to produce a decision I can log and replay, not an agent wandering its own path. And it should see only what it needs, not hold the keys to every system. Fetching the facts myself and handing over one tight brief gives me all of that. The rule I am following is the one senior teams actually use: reach for the simplest shape that works, and only give an agent free rein when the task is open-ended enough to need it. A substitution call is not that. It is a well-shaped decision, so it gets a well-shaped pipeline.

There is one honest exception, worth naming. Sometimes the information should be gathered in steps, not all at once. The clearest case here: I should only pay for a slow "search nearby stores" lookup when there is no good option in the current store and the item is a must-have. Running it on every order would be wasteful. So the real system branches: judge the in-store options first, and only if none is good enough and the item matters, then go look elsewhere. But even that branch belongs in plain code around the model, not inside a free-roaming loop. The model supplies the judgment, "nothing here is acceptable," and the code decides "then check nearby," maybe with a second, focused question to the model. That keeps the branching without giving up the speed, control, and auditability that made the simple shape right to begin with.

**Where the agent stays out.** Naming where it does not act is as important as where it does. It does not run while I am reachable, because the chat already works and my consent is right there. It does not act on restricted items, only refunds or holds them. It does not substitute across a category line, no swapping dairy for a plant milk, unless my own history says I accept that, because a plausible product is not the same as one I want. It does not give a brand-new customer the same freedom it earns with me, it stays on hold-or-refund until it has learned something. And it does not act at all when its confidence is low, it falls back to my safest stated option. An agent that knows the edges of its own authority is the only kind that should be given a card.

---

## Section 6: The hardest objection

Here is the strongest version of the attack, stated the way a skeptic would put it, not softened.

You built a system that spends someone's money and fills their fridge without asking, and you did it on purpose in the one moment they are not watching. When it is wrong, and it will be wrong, there is no chat log where the customer agreed to anything. Instacart's current defaults look dumb next to yours, but they are safe: the customer set them in advance, or the customer tapped approve in the moment. Your agent takes the human out of the single decision where the human's consent was the entire point. And a confidently wrong autonomous buy is worse than a refund, because a refund is at least honest that the system failed, while your agent is wrong with my card in its hand and a tidy reason attached that sounds convincing.

That objection is correct on every count except one. It assumes the alternative is my consent. It is not. This whole case study starts from the moment I am unreachable, and in that moment there is no consent to be had. The real choice is not the agent versus me approving. It is the agent versus a blind shopper guess or an automatic refund, both of which already happen today without my consent. So the bar the agent has to clear is not "as good as me answering the chat." It is "better than the two things that already happen when I do not answer." That is a lower bar, and it is the honest one.

Then comes the mechanism, and I want to sell it as engineering, not generosity. The accept-or-refute backstop caps my downside at zero. If the agent buys the wrong thing, I refuse it, I am refunded, and I keep or bin the item on the company. That one design choice turns the scary part of the objection, spending my money wrongly, into a bounded cost the company chose to carry. And the cost is not dead weight. Every refute is a labeled example that the agent chose badly, every accept is one that it chose well, so the company is buying training signal with refunds instead of paying a labeling team. The agent starts on a short leash and earns a longer one only as its accept rate climbs. Nobody bets the fridge on day one.

> **Behind the decision: why the guarantee is not "being generous."** My first version of this sold the money-back promise as kindness: "we do not want you to miss what you care about." It sounded warm, and warm was the wrong frame, because warm is marketing, and marketing is the one thing this whole approach is built to avoid. So I turned it around. The guarantee is not a gift to the customer, it is a tool for the company. It caps the company's risk while the agent is still bad, and it turns every wrong call into a labeled training example the company would otherwise pay a team to produce. That is engineering, not charity. The harder question was whether to admit, in the same breath, that the guarantee can be gamed, that someone can refuse a perfectly good swap, keep the item, and pocket the refund. Leaving it out would read cleaner. But a sharp reader sees that hole in five seconds, and if I have not named it first, I look like I missed it. Naming my own design's weakness is what earns the right to defend the rest of it.

If I stopped there I would be doing the exact thing this framework exists to prevent. So here is what the mechanism does not fix, said plainly.

It does not fix the outcome. A refund protects my money and my trust, and I still have no milk at midnight, which was the reason I ordered. The guarantee makes it safe to run an imperfect agent. It does not make the agent right. The one action that actually saves the milk is sourcing the real thing, and that is the most expensive and least available action in the set. So the generosity is worth least exactly where my intent is highest, and the design only holds together if the agent stays conservative on those high-intent items instead of hiding behind the refund.

It can be gamed, and worse, it can rot its own data. If refuting means free money back plus keep the item, the company has paid people to refute good substitutions, and the training signal I was proud of fills up with lies. The mechanism that earns trust corrupts the labels it produces. That is not a footnote, it is a design constraint from the first day: cap refunds, do not let high-value items be both kept and refunded, weight each customer's labels by how honest their past refutes have been.

It learns only from the calls it was already willing to make. The agent acts on high-confidence cases and holds or refunds the rest, so it gets graded on the easy decisions and stays blind on the hard ones it avoided. Escaping that trap means sometimes acting on a shakier case on purpose, to learn from it, which costs money and trust in the short run. There is no free version of this.

And the losses come first. The agent is worst on the day it launches, when it makes the most wrong calls, so the cost is front-loaded and the payoff is a promise. This is only worth doing if the churn it prevents is worth more than the refunds it eats, and the customers who enroll and refute the most may be the least profitable ones. That needs real per-customer economics, not a slogan.

So the honest shape of the argument is this. The agent does not beat me answering my phone. Nothing does. It beats the guess and the refund that happen when I cannot answer, it caps my loss at zero while it learns to beat them by more, and it is a bet that a bounded, visible cost today buys a customer who stays and an agent worth more next year. It is only a good bet if the company measures it honestly and can switch it off the day the numbers say it is not working. That measurement is the next section.

---

## Section 7: How I would measure success

The tempting metric is acceptance rate: out of every call the agent made, how often did the customer keep it. It is easy to compute and easy to report, and on its own it lies.

Here is why. An agent can post a beautiful acceptance rate by only ever acting on the easy calls and refunding everything hard. It plays it safe, touches nothing risky, and looks like a star while quietly doing the very thing that started this problem: giving up when the decision was hard. A score that rewards the agent for backing off is the wrong score.

So I would watch two simple things side by side, never one alone:

- **Did it show up?** How often did the agent actually make a call instead of just refunding.
- **Was it right?** When it did make a call, how often did the customer keep it.

The reason for two and not one is that these are the two halves of a single tradeoff. "Was it right" is precision: of the calls the agent made, how many were kept. "Did it show up" is coverage: how often it was willing to act at all. You can drive precision to almost perfect by acting only when totally certain, but then coverage collapses and the agent is useless. You can drive coverage high by acting on everything, but then precision falls and the agent is reckless. Watching only one lets the agent cheat on it by sacrificing the other, so you watch the pair. I use coverage rather than textbook recall on purpose: recall would need to know whether a call the agent chose not to make would have been kept, and we cannot see that, because when it refunds there is no substitute to judge. Coverage is the honest, measurable stand-in.

> **Behind the decision: why I measure coverage, not textbook recall.** The clean, standard metric here would be recall: of all the times the agent should have acted, how often did it. I could not use it, and the reason is worth saying out loud. Recall needs to know whether a call the agent chose not to make would have been the right one. But when the agent refunds instead of substituting, there is no substitute to grade. The counterfactual never happened, so the number is unknowable, and a metric you cannot actually compute is worse than useless, it is a guess wearing a respectable name. So I traded the textbook term for one I can actually measure: coverage, how often the agent was willing to act at all. It is a humbler number. It is also an honest one, and I would rather report a real measure than a rigorous-sounding one whose inputs I would have to invent.

There is one more cut that matters more than any average. The milk matters more than the paper towels. So I would not blend every item into a single number. Using the same intent signals the agent decides with, I would look hardest at the items the customer treats as must-have, because that is where the whole idea is judged. The reason is simple: value here is concentrated in a few items, and an average lets a win on snacks hide a loss on the one item that was the reason for the order. A failure dressed up as a good average is still a failure.

And the honest part. There is one axis where this design loses, at least at first: money. Early on the agent makes its most wrong calls, and the company eats those refunds, so on a short-term cost sheet it looks worse before it looks better. I lead the close on retention, did the customer order again, for a reason: it is the only measure that captures the actual goal, and it is the one number the agent cannot game. It can flatter its acceptance rate by playing safe, but it cannot make me come back unless the item I cared about was actually handled. The whole bet is that the customers who return, because their must-have was taken care of, are worth more than the refunds spent to learn. That is a bet, not a promise, and reordering is how you check it.

---

## Section 8: Limitations, and what production would need

This is a design reasoned from the outside, so let me be clear about what it is not, and where it would need real resources to become real.

**I am guessing at the gap, not reading Instacart's roadmap.** I do not have their internal data or their plans. My assumption is that they do not today make an intent-aware substitute, refund, or hold decision for an absent customer, one that weighs that customer's own history and cart priority and backs off when unsure. I checked what is public, including their November 2025 Catalog Engine, and it reads as product-side intent, understanding what a product is, not customer-side intent, why this person bought this item. If it turns out they already do the customer-side version, this piece is moot, and I would rather say that plainly than pretend otherwise.

**The missing data is my weakness and their strength.** My demo has to fake the signals: a made-up purchase history, a made-up cart. Instacart has the real thing, years of it, per customer, plus live store inventory and shopper routing. Every part of this design that depends on knowing the customer or the shelf gets stronger with real data, not weaker. So the honest claim is that the production system is more feasible than my prototype can show, not less. The prototype understates it.

**Cold start is the real soft spot.** A brand-new customer has no history, so the agent has only their explicit settings and weak category priors, which is thin. The right behavior there is caution: hold or refund rather than guess, and let the accept-or-refute loop earn its way to real intent over the first several orders. It is honest to say the agent is weakest for the customers it knows least, and that it should act like it.

**Source elsewhere is a promise the demo cannot keep.** The fourth action is the one that actually saves the high-intent item, and it is the one I cannot really build. It needs live inventory across nearby stores and a way to dispatch a second pickup, which is real logistics and a real premium, not a token fee. In a demo I can show the agent deciding that sourcing is warranted. I cannot show it being fulfilled. That gap is operational, not intelligence, and it is the clearest place a real platform would go past what I can prototype.

**The guarantee needs real abuse controls at scale.** Section 6 named that the money-back backstop can be gamed and can pollute its own labels. At demo scale that is a note. At real scale it is an incentive-design problem in its own right, needing actual controls: refund caps, item-value limits, and trust weighting on each customer's labels. I am flagging it, not solving it.

**Failures can compound across a cart.** I have treated each item as its own decision, but a real cart tends to fail in clusters. If three items are out at once, three refunds or three imperfect substitutes stack into an order that feels broken, even when each single call was defensible on its own. The calls can also interact: the agent might substitute one item on the assumption that another one made it into the cart, when that one was cut too. At demo scale I judge each item alone. At real scale the agent would need to see the cart as a whole, and know when enough has gone wrong that the honest move is to stop substituting and hand the order to a person.

**What the running slice is, and is not.** The closing section shows four worked examples. It is a language model I prompt, with illustrative inputs I label clearly as made up. It is there to show the reasoning, the four-way decision, and the abstain behavior, not to prove numbers. The numbers in this piece come from cited studies, not from my demo, and I keep those two things apart on purpose.

---

## Section 9: Here it is running

Everything above is design. This is the design running. Rather than four unrelated demos, this is one order from one customer. Maria places a late-night order and falls asleep. Four of her items are out of stock, and she cannot be reached. The agent works each one in turn, and across the four it lands on all four actions it can take: substitute, source elsewhere, hold, refund. These are the literal outputs of the small prototype that ships with this piece: code assembles a brief, hands it to the model once, and the model returns a single action. The briefs are synthetic and I label them as such, but they are the kind of signals the real system would read. The reasons are the model's own words, with em dashes swapped for commas so they read cleanly here. There are no success rates in this section. Those belong to the cited studies, not to a handful of examples I wrote. One note on the numbers: confidence is how sure the agent is in the action it took, so a firm hold or a firm refund scores high, not low.

You can watch this same order play out step by step in the interactive demo: https://punyaramaswamy.github.io/punyaramaswamy/

**Item 1 of 4: her weekly organic milk, a close match on the shelf. Decision: substitute.**

*What the agent is handed (the brief):*
- Missing item: Organic Whole Milk, 1 gal
- Why it triggered: out of stock, no saved replacement, customer not answering
- What it knows: bought 14 times, note reads "organic only please," high intent
- Instacart's candidate list: (a) Organic Valley Organic Whole Milk, 1 gal, +$0.80, organic  (b) Store Brand Whole Milk, 1 gal, -$1.50, not organic  (c) Organic Valley Organic 2% Milk, 1 gal, +$0.80, wrong fat type
- Nearby stores: not checked, since a good in-store match exists

*What the agent returned:*
> action: **commit_substitution**
> chosen_item: Organic Valley Organic Whole Milk, 1 gal
> confidence: 0.95
> reason: "This is an exact match: organic whole milk in the same 1-gallon size. The customer explicitly requested organic only, and this delivers on that promise with a trusted brand and minimal price increase."
> requires_confirmation: false

*Without the agent:* the shopper grabs the cheaper store brand, closest on price and shelf position, and Maria loses the organic milk she actually ordered for.

**Item 2 of 4: her usual yogurt, nothing organic on the shelf. Decision: source elsewhere.**

*What the agent is handed (the brief):*
- Missing item: Stonyfield Organic Whole Milk Yogurt, 32 oz
- Why it triggered: out of stock, no saved replacement, customer not answering
- What it knows: bought 11 times, note reads "weekly staple," high intent
- Instacart's candidate list: (a) Store Brand Plain Whole Milk Yogurt, 32 oz, -$1.30, not organic. That is the only in-store option.
- Nearby stores: checked, because the shelf was weak and the item is a must-have. The exact Stonyfield Organic Whole Milk Yogurt, 32 oz, is in stock at a Sprouts 2.4 miles away, about $1.40 more.

*What the agent returned:*
> action: **dispatch_second_pickup**
> chosen_item: Stonyfield Organic Whole Milk Yogurt, 32 oz
> store: Sprouts, 2.4 mi
> confidence: 0.92
> reason: "This is a weekly staple with high purchase intent and 11 prior buys, the customer clearly depends on this specific organic brand. An exact match is available nearby within the price cap, so a second pickup keeps the promise without compromise."
> requires_confirmation: false

*Without the agent:* the shopper grabs a non-organic store brand Maria would not buy, or the default refunds and she has no yogurt. Neither one gets her the thing she ordered for.

**Item 3 of 4: wine for Friday dinner, a category the agent may not swap on its own. Decision: hold.**

*What the agent is handed (the brief):*
- Missing item: Meiomi Pinot Noir, 750 ml
- Why it triggered: out of stock, no saved replacement, customer not answering
- What it knows: bought 3 times, note reads "for Friday dinner," high intent, alcohol (a no-substitute category)
- Instacart's candidate list: (a) Josh Cellars Pinot Noir, 750 ml, +$1.00  (b) La Crema Pinot Noir, 750 ml, +$3.00
- Nearby stores: not checked

*What the agent returned:*
> action: **request_hold**
> proposed_item: Josh Cellars Pinot Noir, 750 ml
> confidence: 0.95
> reason: "This is a high-intent item for a specific occasion (Friday dinner), but alcohol substitutions require customer confirmation since no_substitute_category is true. We'll hold for the customer to confirm their preference at delivery."
> requires_confirmation: true

*Without the agent:* the shopper either swaps a bottle Maria did not choose, in a category where that is not allowed, or the default refunds and the wine for Friday is simply gone with no chance to fix it.

**Item 4 of 4: a specialty tomato she bought once, no close match on the shelf. Decision: refund.**

*What the agent is handed (the brief):*
- Missing item: Cento San Marzano DOP Whole Peeled Tomatoes, 28 oz
- Why it triggered: out of stock, no saved replacement, customer not answering
- What it knows: bought once, no pattern, no note, low intent, low stakes
- Instacart's candidate list: (a) Store Brand Tomato Paste, 6 oz, -$2.20  (b) Ro-Tel Diced Tomatoes and Green Chilies, 10 oz, -$1.80
- Nearby stores: not checked, since the item is low intent

*What the agent returned:*
> action: **issue_refund**
> confidence: 0.85
> reason: "No suitable substitute is available. The original item is a specific premium San Marzano tomato product (28 oz), while the in-store candidates are fundamentally different products, one is tomato paste concentrate and the other is a seasoned diced tomato blend, neither of which are close matches. Since this is a low-intent pantry item, a refund is the best path forward."
> requires_confirmation: false

*Without the agent:* the shopper picks a can at random that Maria may not want, and she comes back to a product she did not choose. Here, refunding is the honest move.

One order, one sleeping customer, four out-of-stock items, and four different calls. The same agent, reading the same kind of brief each time, lands on substitute, source elsewhere, hold, or refund depending on what the item means to Maria and what the rules allow. That is the whole design in miniature: not a better product, a better decision, and the good sense to stop when it does not know enough to make one.

---

## References

- Instacart Engineering, [How Instacart Uses Machine Learning to Suggest Replacements for Out-of-Stock Products](https://tech.instacart.com/how-instacart-uses-machine-learning-to-suggest-replacements-for-out-of-stock-products-8f80d03bb5af)
- Instacart Docs, [Replacements](https://docs.instacart.com/storefront/learn_about_your_storefront/cart_and_checkout/replacements/)
- Instacart Help Center, [Adding item and replacement instructions](https://www.instacart.com/help/section/360007902831/360039162252)
- Instacart Shopper Community, [Providing a more straightforward replacements experience](https://company.instacart.com/shopper-community/providing-a-more-straightforward-replacements-experience)
- Instacart Help Center, [Chat with your shopper](https://www.instacart.com/help/section/2516384192)
- Instacart, [Instacart Announces New Enterprise AI Solutions (Catalog Engine), November 2025](https://www.prnewswire.com/news-releases/instacart-announces-new-enterprise-ai-solutions-to-democratize-ai-for-grocers-of-all-sizes-302603735.html)
- Laporte, Jagabathula, and Corsten, [Personalized Substitution Suggestions in Online Grocery Retailing](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5009043)
