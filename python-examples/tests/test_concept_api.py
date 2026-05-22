import logging
import os
import pytest

from .auth_token import load_token
from .sample_output import log_sample
from termhub import ConceptApi, ResultListConcept


@pytest.fixture(scope="module")
def concept_api():
    """
    Fixture to return a ConceptApi object
    """
    return ConceptApi()


class TestConceptApi:
    """
    Class to tests the find concept by search term endpoint. Make sure you have your authorization token by running
    test_login.py
    """
    # Create logger from pytest.ini settings
    logger = logging.getLogger(__name__)
    
    term: str = "SNOMEDCT"
    query: str = "diabetes"
    project_id: str = "sandbox"
    token: str = load_token()
    
    def test_get_concept_by_search_term(self, concept_api):
        """
        Test the find concept by search term endpoint with SNOMEDCT terminology, a query for diabetes, in the sandbox
        project. This will call the termhub api and return the results of the search
        """
        # SETUP - Using global vars unless otherwise listed below
        limit: int = 5
        headers: dict[str, str] = {"Authorization": f"Bearer {self.token}"}
        
        # ACT
        self.logger.info(f"  Getting {self.term} concept for {self.query}...")
        response: ResultListConcept = concept_api.find_project_concepts(self.project_id, self.term, self.query, None, None,
                                                                limit,
                                                                None, None,
                                                                None, None, None, _headers=headers)
        
        # ASSERT
        assert response is not None, "ERROR: Response is None"
        
        log_sample(self.logger, f"Concept search for {self.query}", response)
    
    def test_get_concept_from_query_and_expression(self, concept_api):
        """
        Test the find concept by search term and expression endpoint with SNOMEDCT terminology, a query for diabetes,
        and an expression for diabetes mellitus in the sandbox project. This will call the termhub api and return the
        results of the search
        """
        # SETUP - Using global vars unless otherwise listed below
        token: str = load_token()
        expression: str = "<<64572001"
        offset: int = 0
        limit: int = 10
        headers: dict[str, str] = {"Authorization": f"Bearer {token}"}
        
        # ACT
        self.logger.info(f"  Getting {self.term} concept for {self.query} and {expression}...")
        response: ResultListConcept = concept_api.find_project_concepts(self.project_id, self.term, self.query, expression,
                                                                offset, limit, None, None, None, None, None,
                                                                _headers=headers)
        
        # ASSERT
        assert response is not None, "ERROR: Response is None"
        
        log_sample(self.logger, f"Concept search for {self.query} with expression", response)
    
    def test_get_concept_by_query_and_include_param(self, concept_api):
        """
        Test the find concept by search term endpoint with SNOMEDCT terminology, a query for diabetes,
        and the include parameter set to parents in the sandbox project. This will call the termhub api and return
        the results
        """
        # SETUP - Using global vars unless otherwise listed below
        limit: int = 5
        include: str = "parents"
        headers: dict[str, str] = {"Authorization": f"Bearer {self.token}"}
        
        # ACT
        self.logger.info(f"  Getting {self.term} concept for {self.query} with include params...")
        response: ResultListConcept = concept_api.find_project_concepts(self.project_id, self.term, self.query, None, None,
                                                                limit, None, None, None, None, include,
                                                                _headers=headers)
        
        # ASSERT
        assert response is not None, "ERROR: Response is None"
        
        log_sample(self.logger, f"Concept search for {self.query} with parents included", response)
