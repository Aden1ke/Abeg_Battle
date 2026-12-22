# Abeg Battle
 
**Beg your older sibling, card by card.**
 
Abeg Battle is a funny web game where last borns ask older siblings for money. The last born hides one card and sends a challenge link on WhatsApp. The sibling picks a defence without seeing it. Both cards flip, and the result decides whether the sibling pays nothing, half or all.
 
Built solo for GenHacks 2026 (track: Open).
 
- Live demo: `ADD LINK`
- Demo video: `ADD LINK`
 
## The problem
 
Asking family for money is awkward, and so is saying no. Abeg Battle turns that moment into a short game that both people can laugh at, so a real conversation starts without the pressure.
 
The app never holds or moves money. Siblings pay through their own bank apps.
 
## How a battle works
 
1. The last born enters an amount, picks a reason and hides one attack card.
2. The app creates a link to share on WhatsApp.
3. The sibling opens it, with no signup, and picks one defence card.
4. Both cards flip. The sibling pays nothing, half or all.
5. The sibling sends the verdict back on WhatsApp.
6. Either side can tap **Revenge**: roles swap and a new battle starts.
 
## Cards and payouts
 
Share of the amount asked that the sibling pays:
 
| Attack \ Defence | Mummy is on my side | Remember my charger? | Network is bad | I'm also broke |
|---|---|---|---|---|
| I'll tell Mummy | Nothing | 50% | 50% | 100% |
| Remember when I covered for you? | 100% | Nothing | 50% | 50% |
| Oriki attack | 50% | 100% | Nothing | 50% |
| Puppy eyes | 50% | 50% | 100% | Nothing |
 
Each defence blocks one attack, loses to one and splits the other two, so neither side starts ahead. Half amounts round down to the nearest ₦100.
 
## Words you may not know
 
- **Abeg:** Nigerian Pidgin for "please".
- **Oriki:** Yoruba praise poetry. The attack card flatters the sibling until they soften.
- **Odogwu:** Igbo for a big, respected man. It appears in the verdict lines.
 
## Status
 
| Feature | Status |
|---|---|
| Create battle and share link | `UPDATE` |
| Defence picking | `UPDATE` |
| Card flip and result | `UPDATE` |
| Revenge battle | `UPDATE` |
| WhatsApp link preview | `UPDATE` |
 

 
## Tech
 
- Python and Django
- HTML, CSS and a little JavaScript (the flip is pure CSS)
- SQLite for development, PostgreSQL for deployment
 
## Run it locally
 
```bash
git clone https://github.com/YOUR-USERNAME/abeg-battle.git
cd abeg-battle
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
```
 
Open http://127.0.0.1:8000.
 
## Safety
 
- Battle links are hard to guess and expire after 48 hours.
- Only nicknames are collected. No bank details or contacts.
- "I no dey play" ends a battle at any time.
- Jokes stay playful, with no insults about body, religion or family hardship.
 
## AI disclosure
 
AI tools were used to review and edit code and to help plan the project. All design decisions, card rules and the final code were written and checked by me.
 
` TOOLS USED`
 
## License
 
MIT
 