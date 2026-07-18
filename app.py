import streamlit as st
import time
import json
import re

st.set_page_config(page_title="Enterprise Workflow Agent", layout="wide", page_icon="🤖")

# --- Production-Ready Agent Architecture (Simulated) ---

class AuditLogger:
    @staticmethod
    def log(step: str, action: str, details: dict):
        if "audit_log" not in st.session_state:
            st.session_state.audit_log = []
        entry = {
            "timestamp": time.strftime("%H:%M:%S"),
            "step": step,
            "action": action,
            "details": details
        }
        st.session_state.audit_log.append(entry)

# Mock External Tools (Simulating real API integrations)
class CRMTool:
    @staticmethod
    def get_customer_history(entity_hint: str):
        time.sleep(1) # Simulate network latency
        if "acme" in entity_hint.lower():
            return {"customer_id": "ACM-992", "tier": "Enterprise", "history": "CloudSync Pro (50 licenses)"}
        return {"customer_id": "Unknown", "tier": "Standard", "history": None}

class PricingTool:
    @staticmethod
    def calculate_quote(product: str, quantity: int):
        time.sleep(1) # Simulate network latency
        base_prices = {"cloudsync pro": 120.00, "datavault": 85.50, "apisec": 200.00}
        price = base_prices.get(product.lower(), 150.00)
        return {"product": product, "unit_price": price, "total": price * quantity}

# LLM / NLP Module (Mocked to avoid API key requirement)
class NLPProcessor:
    @staticmethod
    def parse_unstructured_text(text: str):
        AuditLogger.log("NLP", "Intent Extraction", {"raw_input_length": len(text)})
        time.sleep(1) # Simulate LLM processing
        
        # Heuristic extraction logic
        customer = "Acme Corp" if "acme" in text.lower() else "Unknown"
        product = "CloudSync Pro" if "cloud" in text.lower() else "Unknown"
        
        # Ambiguity check
        quantity_match = re.search(r'\b(\d+)\b', text)
        quantity = int(quantity_match.group(1)) if quantity_match else None
        
        confidence = 0.95
        ambiguities = []
        
        if not quantity:
            confidence = 0.60 # Ambiguous quantity
            ambiguities.append("Missing explicit quantity")
        if customer == "Unknown":
            confidence -= 0.20
            ambiguities.append("Unknown customer entity")
            
        return {
            "customer": customer,
            "product": product,
            "quantity": quantity,
            "confidence": max(0, confidence),
            "ambiguities": ambiguities
        }

# --- Streamlit State Management ---
if "workflow_state" not in st.session_state:
    st.session_state.workflow_state = "idle"
if "extracted_data" not in st.session_state:
    st.session_state.extracted_data = {}
if "quote_details" not in st.session_state:
    st.session_state.quote_details = {}

# --- Sidebar: Audit & Telemetry ---
with st.sidebar:
    st.header("📊 Audit & Telemetry")
    if st.session_state.get("audit_log"):
        for log in reversed(st.session_state.audit_log):
            st.markdown(f"**[{log['timestamp']}] {log['step']}**")
            st.caption(f"Action: {log['action']}")
            st.code(json.dumps(log['details'], indent=2), language="json")
    else:
        st.info("No events yet. Trigger a workflow to see telemetry.")
    
    st.divider()
    if st.button("🔄 Reset Workflow"):
        st.session_state.workflow_state = "idle"
        st.session_state.audit_log = []
        st.session_state.extracted_data = {}
        st.session_state.quote_details = {}
        st.rerun()

# --- Main Application Logic ---
st.title("🤖 Enterprise Workflow Automation Agent")
st.markdown("### Scenario: B2B Sales Quote Generation")
st.markdown("A production-ready multi-step agent handling ambiguous inputs, external tool execution, and Human-in-the-Loop (HITL) checkpoints.")

# Workflow State Machine
if st.session_state.workflow_state == "idle":
    st.subheader("1. Ingestion: Unstructured Input")
    sample_email = "Hey, it's John from Acme Corp. We need to add more licenses for that cloud sync software we use. Need it by Friday. Thanks!"
    input_text = st.text_area("Incoming Email / Ticket:", value=sample_email, height=150)
    
    if st.button("🚀 Trigger Agent Workflow"):
        if input_text.strip():
            AuditLogger.log("Ingestion", "Workflow Triggered", {"source": "email"})
            st.session_state.input_text = input_text
            st.session_state.workflow_state = "extracting"
            st.rerun()

elif st.session_state.workflow_state == "extracting":
    st.subheader("2. Agent Extraction & Ambiguity Handling")
    with st.spinner("Agent parsing unstructured data via LLM..."):
        data = NLPProcessor.parse_unstructured_text(st.session_state.input_text)
        AuditLogger.log("Extraction", "NLP Parse Complete", data)
        
        # Dynamic routing based on confidence score
        if data["confidence"] < 0.8:
            st.session_state.workflow_state = "resolving_ambiguity"
            st.session_state.extracted_data = data
            st.rerun()
        else:
            st.session_state.extracted_data = data
            st.session_state.workflow_state = "generating_quote"
            st.rerun()

elif st.session_state.workflow_state == "resolving_ambiguity":
    st.subheader("3. HITL: Ambiguity Resolution")
    st.warning(f"⚠️ Low Confidence ({st.session_state.extracted_data['confidence']*100:.0f}%): {', '.join(st.session_state.extracted_data['ambiguities'])}")
    st.info("Agent requires human operator input to resolve missing parameters before executing external tools.")
    
    with st.form("ambiguity_form"):
        quantity = st.number_input("Please specify the exact quantity needed:", min_value=1, value=10)
        submitted = st.form_submit_button("Resolve & Continue")
        
        if submitted:
            st.session_state.extracted_data["quantity"] = quantity
            st.session_state.extracted_data["confidence"] = 1.0
            AuditLogger.log("HITL", "Ambiguity Resolved", {"resolved_quantity": quantity})
            st.session_state.workflow_state = "generating_quote"
            st.rerun()

elif st.session_state.workflow_state == "generating_quote":
    st.subheader("4. Tool Execution")
    data = st.session_state.extracted_data
    with st.spinner("Invoking external APIs (CRM & Pricing Engine)..."):
        crm_data = CRMTool.get_customer_history(data["customer"])
        AuditLogger.log("Tool Execution", "CRM Lookup", crm_data)
        
        product_name = "CloudSync Pro" if crm_data["customer_id"] == "ACM-992" else data["product"]
        pricing_data = PricingTool.calculate_quote(product_name, data["quantity"])
        AuditLogger.log("Tool Execution", "Pricing Calculation", pricing_data)
        
        st.session_state.quote_details = {
            "customer_id": crm_data["customer_id"],
            "customer_tier": crm_data["tier"],
            "product": pricing_data["product"],
            "quantity": data["quantity"],
            "unit_price": pricing_data["unit_price"],
            "total": pricing_data["total"]
        }
        st.session_state.workflow_state = "awaiting_approval"
        st.rerun()

elif st.session_state.workflow_state == "awaiting_approval":
    st.subheader("5. HITL Checkpoint: Final Review")
    quote = st.session_state.quote_details
    
    st.markdown("#### Draft Proposal")
    c1, c2 = st.columns(2)
    c1.metric("Customer", f"{quote['customer_id']} ({quote['customer_tier']})")
    c2.metric("Total Quote", f"${quote['total']:,.2f}")
    
    st.markdown(f"""
    | Product | Quantity | Unit Price | Total |
    |---|---|---|---|
    | {quote['product']} | {quote['quantity']} | ${quote['unit_price']:,.2f} | **${quote['total']:,.2f}** |
    """)
    
    st.info("Agent has drafted this proposal. As the authorized approver, please review and authorize execution.")
    
    col1, col2 = st.columns(2)
    if col1.button("✅ Approve & Dispatch to Salesforce"):
        AuditLogger.log("Execution", "Quote Approved", {"final_total": quote['total']})
        st.session_state.workflow_state = "completed"
        st.rerun()
    if col2.button("❌ Reject Workflow"):
        AuditLogger.log("Execution", "Quote Rejected", {})
        st.session_state.workflow_state = "rejected"
        st.rerun()

elif st.session_state.workflow_state == "completed":
    st.success("✅ Workflow Completed Successfully!")
    st.balloons()
    st.markdown("Agent has dispatched the quote to Salesforce and sent the email via SendGrid.")
    
elif st.session_state.workflow_state == "rejected":
    st.error("❌ Workflow Rejected.")
    st.markdown("The agent has cancelled the workflow and closed the ticket.")