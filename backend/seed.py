"""Auto-seed on startup — creates tables, admin user, 4 departments, global vocab."""
import asyncio, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import select
from app.db.session import AsyncSessionLocal, engine, Base
from app.models.models import User, Department, VocabularyTerm, new_uuid
from app.core.security import get_password_hash
from app.utils import dump_json

DEPARTMENTS = [
    {"name": "Information Technology", "code": "IT", "description": "IT infrastructure & support",
     "context_keywords": {"issue": "support ticket", "line": "network connection", "down": "system unavailable",
                          "apple": "Apple Inc. product", "performance": "system metrics", "ticket": "incident ticket"}},
    {"name": "Finance & Accounts", "code": "FIN", "description": "Accounting and financial reporting",
     "context_keywords": {"issue": "invoice discrepancy", "stock": "financial stock/shares",
                          "bill": "invoice or payment", "order": "purchase order", "report": "financial report"}},
    {"name": "Human Resources", "code": "HR", "description": "People operations",
     "context_keywords": {"issue": "employee grievance", "report": "attendance/appraisal report",
                          "release": "employee exit", "ticket": "leave request", "performance": "appraisal"}},
    {"name": "Sales & CRM", "code": "SALES", "description": "Customer acquisition",
     "context_keywords": {"order": "customer/sales order", "stock": "product availability",
                          "performance": "sales figures", "line": "product line", "lead": "sales prospect"}},
]

VOCAB = [
    {"term": "ERP",  "definition": "Enterprise Resource Planning system (SAP/Oracle/Tally)", "aliases": ["erp system", "the system"]},
    {"term": "CRM",  "definition": "Customer Relationship Management platform",               "aliases": ["crm system"]},
    {"term": "MIS",  "definition": "Management Information System — internal dashboard",      "aliases": ["mis report"]},
    {"term": "TAT",  "definition": "Turn-Around Time — time to complete a task",              "aliases": ["turnaround time"]},
    {"term": "PO",   "definition": "Purchase Order — official vendor order",                  "aliases": ["purchase order"]},
    {"term": "SLA",  "definition": "Service Level Agreement — committed resolution time",     "aliases": ["service level"]},
    {"term": "KPI",  "definition": "Key Performance Indicator",                               "aliases": []},
    {"term": "GRN",  "definition": "Goods Receipt Note — delivery confirmation document",     "aliases": ["goods receipt"]},
    {"term": "BOM",  "definition": "Bill of Materials — list of raw materials for a product", "aliases": ["bill of materials"]},
    {"term": "EOD",  "definition": "End of Day — business day deadline",                      "aliases": ["end of day"]},
    {"term": "SPOC", "definition": "Single Point of Contact",                                 "aliases": []},
    {"term": "L1",   "definition": "Level 1 support — first-line helpdesk",                   "aliases": ["level 1", "tier 1"]},
    {"term": "L2",   "definition": "Level 2 support — escalated technical support",           "aliases": ["level 2", "tier 2"]},
]


async def seed():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        # Admin user
        r = await db.execute(select(User).where(User.username == "admin"))
        if not r.scalar_one_or_none():
            db.add(User(id=new_uuid(), email="admin@enterprise.local", username="admin",
                        hashed_password=get_password_hash("Admin@1234"),
                        full_name="System Administrator", role="admin", is_active=True))
            print("✓ admin / Admin@1234")

        # Demo user
        r = await db.execute(select(User).where(User.username == "demo"))
        if not r.scalar_one_or_none():
            db.add(User(id=new_uuid(), email="demo@enterprise.local", username="demo",
                        hashed_password=get_password_hash("Demo@1234"),
                        full_name="Demo Employee", role="employee", is_active=True))
            print("✓ demo / Demo@1234")

        # Departments
        for d in DEPARTMENTS:
            r = await db.execute(select(Department).where(Department.code == d["code"]))
            if not r.scalar_one_or_none():
                db.add(Department(id=new_uuid(), name=d["name"], code=d["code"],
                                  description=d["description"],
                                  context_keywords=dump_json(d["context_keywords"])))
                print(f"✓ Dept: {d['code']}")

        # Global vocabulary
        for v in VOCAB:
            r = await db.execute(select(VocabularyTerm).where(VocabularyTerm.term == v["term"]))
            if not r.scalar_one_or_none():
                db.add(VocabularyTerm(id=new_uuid(), term=v["term"], definition=v["definition"],
                                      aliases=dump_json(v["aliases"]), is_global=True))
                print(f"✓ Vocab: {v['term']}")

        await db.commit()
    print("\n✅ Ready — open http://localhost:5173")


if __name__ == "__main__":
    asyncio.run(seed())
