# rag/schema_index.py
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

schema_docs = [
    # User table
    """
    Table: User
    Columns:
      - id (Primary Key, AutoField)
      - user_code (CharField, unique)
      - username (CharField, unique)
      - email (EmailField, unique)
      - first_name (CharField, nullable)
      - last_name (CharField, nullable)
      - role (CharField, choices: player, admin, default=player)
      - is_active (BooleanField, default=True)
      - kyc_verified (BooleanField, default=False)
      - sign_in_ip (GenericIPAddressField, nullable)
      - last_login (DateTimeField, auto_now)
      - created_at (DateTimeField, auto_now_add)
      - updated_at (DateTimeField, auto_now)
    """,

    # Ticket table
    """
    Table: Ticket
    Columns:
      - id (Primary Key, AutoField)
      - user_id (ForeignKey -> User.id)
      - ticket_number (CharField)
      - game_name (CharField)
      - price (DecimalField, max_digits=10, decimal_places=2)
      - status (CharField, choices: active, cancelled, expired, default=active)
      - purchased_at (DateTimeField, auto_now_add)
      - draw_date (DateTimeField)
      - created_at (DateTimeField, auto_now_add)
      - updated_at (DateTimeField, auto_now)
    """,

    # Bet table
    """
    Table: Bet
    Columns:
      - id (Primary Key, AutoField)
      - user_id (ForeignKey -> User.id)
      - ticket_id (ForeignKey -> Ticket.id)
      - bet_amount (DecimalField, max_digits=10, decimal_places=2)
      - win_amount (DecimalField, nullable, blank=True)
      - status (CharField, choices: pending, won, lost, default=pending)
      - placed_at (DateTimeField, auto_now_add)
      - resolved_at (DateTimeField, nullable)
      - created_at (DateTimeField, auto_now_add)
      - updated_at (DateTimeField, auto_now)
    """,

    # Relationships
    """
    Relation: User 1---N Ticket (a user can have many tickets)
    Relation: User 1---N Bet (a user can have many bets)
    Relation: Ticket 1---N Bet (a ticket can have many bets)
    """,

    # Business rules for win_amount
    """
    Important rules for win_amount:
      - win_amount is only populated when Bet.status = 'won'.
      - For pending or lost bets, win_amount is NULL.
      - Queries about "wins", "total winnings", or "potential win" should only consider Bet rows where status = 'won'.
    """,

    # Datetime filter rules
    """
    Datetime Filters (PostgreSQL, all calendar rules are IST based):
    
    Important distinctions:
      - "yesterday" → previous **calendar day** in IST (00:00:00 to 23:59:59).
      - "last day" → last 24 hours from current timestamp (rolling window).
    
    PostgreSQL examples:
    
      -- TODAY (calendar IST)
      WHERE placed_at >= (date_trunc('day', now() AT TIME ZONE 'Asia/Kolkata') AT TIME ZONE 'Asia/Kolkata')
        AND placed_at <  ((date_trunc('day', now() AT TIME ZONE 'Asia/Kolkata') + interval '1 day') AT TIME ZONE 'Asia/Kolkata')

      -- YESTERDAY (calendar IST)
      WHERE placed_at >= ((date_trunc('day', now() AT TIME ZONE 'Asia/Kolkata') - interval '1 day') AT TIME ZONE 'Asia/Kolkata')
        AND placed_at <  ( date_trunc('day',  now() AT TIME ZONE 'Asia/Kolkata')                       AT TIME ZONE 'Asia/Kolkata')

      -- LAST 7 DAYS (calendar IST, including today)
      WHERE placed_at >= ((date_trunc('day', now() AT TIME ZONE 'Asia/Kolkata') - interval '6 day') AT TIME ZONE 'Asia/Kolkata')
        AND placed_at <  ((date_trunc('day', now() AT TIME ZONE 'Asia/Kolkata') + interval '1 day') AT TIME ZONE 'Asia/Kolkata')

      -- LAST 30 DAYS (calendar IST, including today)
      WHERE placed_at >= ((date_trunc('day', now() AT TIME ZONE 'Asia/Kolkata') - interval '29 day') AT TIME ZONE 'Asia/Kolkata')
        AND placed_at <  ((date_trunc('day', now() AT TIME ZONE 'Asia/Kolkata') + interval '1 day') AT TIME ZONE 'Asia/Kolkata')

      -- THIS MONTH (IST)
      WHERE placed_at >= ((date_trunc('month', now() AT TIME ZONE 'Asia/Kolkata')) AT TIME ZONE 'Asia/Kolkata')
        AND placed_at <  ((date_trunc('month', now() AT TIME ZONE 'Asia/Kolkata') + interval '1 month') AT TIME ZONE 'Asia/Kolkata')

      -- LAST MONTH (IST)
      WHERE placed_at >= ((date_trunc('month', now() AT TIME ZONE 'Asia/Kolkata') - interval '1 month') AT TIME ZONE 'Asia/Kolkata')
        AND placed_at <  ( date_trunc('month',  now() AT TIME ZONE 'Asia/Kolkata')                       AT TIME ZONE 'Asia/Kolkata')

      -- LAST DAY (rolling 24h)
      WHERE placed_at >= (now() - interval '24 hours')

      -- LAST HOUR (rolling)
      WHERE placed_at >= (now() - interval '1 hour')

      Never use SQLite-specific syntax such as DATE('now', '-1 day'), julianday(), or strftime().
 
    """
]

def build_schema_index():
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vectorstore = FAISS.from_texts(schema_docs, embeddings)
    vectorstore.save_local("schema_index")
    return vectorstore
