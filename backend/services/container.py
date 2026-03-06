from __future__ import annotations

from agents.ceo_agent import CEOAgent
from agents.enrichment_agent import LeadEnrichmentAgent
from agents.lead_agent import LeadFinderAgent
from agents.outreach_agent import OutreachAgent
from agents.pricing_agent import PricingAgent
from agents.sales_agent import SalesAgent
from backend.payments.payment_service import PaymentService
from integrations.apify_client import ApifyMapsClient
from integrations.exa_client import ExaSearchClient
from integrations.nevermined_client import NeverminedClient
from integrations.privy_client import PrivyWalletClient


class ServiceContainer:
    def __init__(self) -> None:
        self.apify = ApifyMapsClient()
        self.exa = ExaSearchClient()
        self.nevermined = NeverminedClient()
        self.privy = PrivyWalletClient()

        self.finder = LeadFinderAgent(self.apify)
        self.enrichment = LeadEnrichmentAgent(self.exa)
        self.outreach = OutreachAgent()
        self.pricing = PricingAgent()
        self.sales = SalesAgent()
        self.ceo = CEOAgent(
            finder=self.finder,
            enrichment=self.enrichment,
            outreach=self.outreach,
            pricing=self.pricing,
            sales=self.sales,
        )
        self.payments = PaymentService(self.nevermined, self.privy)


container: ServiceContainer | None = None


def init_container() -> ServiceContainer:
    global container
    container = ServiceContainer()
    return container


def get_container() -> ServiceContainer:
    if container is None:
        raise RuntimeError("Service container not initialized")
    return container
