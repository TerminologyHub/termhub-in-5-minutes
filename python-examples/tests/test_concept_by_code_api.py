import os
import logging
import pytest

from .auth_token import load_token
from .sample_output import log_sample
from termhub import Concept, ConceptByCodeApi, ResultListConceptRelationship, ResultListConceptTreePosition


@pytest.fixture(scope="module")
def concept_by_code_api():
    """
    Fixture to return a ConceptByCodeApi object
    """
    return ConceptByCodeApi()


class TestConceptByCodeApi:
    """
    Test case to get a concept's trees by code. Make sure you have your authorization token by running test_login.py
    """
    # Create logger from pytest.ini settings
    logger = logging.getLogger(__name__)
    terminology: str = "SNOMEDCT"
    project_id: str = "sandbox"
    token: str = load_token()
    
    def test_get_concept_trees(self, concept_by_code_api):
        """
        Test the get concept trees by code endpoint with SNOMEDCT terminology and a code for diabetes in the sandbox
        project. This will call the termhub api and return the results
        """
        # SETUP
        code: str = "73211009"
        headers: dict[str, str] = {"Authorization": f"Bearer {self.token}"}
        
        # ACT
        self.logger.info(f"  Getting {self.terminology} concept trees for {code}...")
        response: ResultListConceptTreePosition = concept_by_code_api.find_tree_positions(self.project_id,
                                                                                          self.terminology, code, None,
                                                                                          None, None, None, None,
                                                                                          _headers=headers)
        
        # ASSERT
        assert response is not None, "ERROR: Response is None"
        
        log_sample(self.logger, "Concept trees", response)
    
    def test_get_concept_by_code(self, concept_by_code_api):
        """
        Test the get concept by code endpoint with SNOMEDCT terminology and a code for diabetes in the sandbox
        project. This will call the termhub api and return the results
        """
        # SETUP
        code: str = "73211009"
        headers: dict[str, str] = {"Authorization": f"Bearer {self.token}"}
        
        # ACT
        self.logger.info(f"  Getting {self.terminology} concept for {code}...")
        response: Concept = concept_by_code_api.get_concept(self.project_id, self.terminology, code, None,
                                                            _headers=headers)
        
        # ASSERT
        assert response is not None, "ERROR: Response is None"
        
        log_sample(self.logger, "Concept", response)
    
    def test_get_concept_by_code_with_include_param(self, concept_by_code_api):
        """
        Test the get concept by code endpoint with SNOMEDCT terminology and a code for diabetes in the sandbox
        project and an include parameter passed. This will call the termhub api and return the results
        """
        # SETUP
        code: str = "73211009"
        include: str = "full"
        headers: dict[str, str] = {"Authorization": f"Bearer {self.token}"}
        
        # ACT
        self.logger.info(f"  Getting concept for {code} with full include...")
        response: Concept = concept_by_code_api.get_concept(self.project_id, self.terminology, code, include,
                                                            _headers=headers)
        
        # ASSERT
        assert response is not None, "ERROR: Response is None"
        
        log_sample(self.logger, "Concept with include set to full", response)
    
    def test_get_concept_inverse_relationships_by_code(self, concept_by_code_api):
        """
        Test the get concept inverse relationships by code endpoint with SNOMEDCT terminology and a code for diabetes in
        the sandbox project. This will call the termhub api and return the results
        """
        # SETUP
        code: str = "113331007"
        headers: dict[str, str] = {"Authorization": f"Bearer {self.token}"}
        
        # ACT
        self.logger.info(f"  Getting {self.terminology} concept inverse relationships for {code}...")
        response: ResultListConceptRelationship = concept_by_code_api.find_concept_inverse_relationships(
            self.project_id,
            self.terminology, code, None,
            None, None, None, None,
            _headers=headers)
        
        # ASSERT
        assert response is not None, "ERROR: Response is None"
        
        log_sample(self.logger, "Concept inverse relationships", response)
    
    def test_get_concept_relationships_by_code(self, concept_by_code_api):
        """
        Test the get concept relationships by code endpoint with SNOMEDCT terminology and a code for diabetes in
        the sandbox project. This will call the termhub api and return the results
        """
        # SETUP
        code: str = "73211009"
        headers: dict[str, str] = {"Authorization": f"Bearer {self.token}"}
        
        # ACT
        self.logger.info(f"  Getting {self.terminology} concept relationships for {code}...")
        response: ResultListConceptRelationship = concept_by_code_api.find_concept_relationships(self.project_id, self.terminology, code,
                                                                            None, None, None, None, None,
                                                                            _headers=headers)
        
        # ASSERT
        assert response is not None, "ERROR: Response is None"
        log_sample(self.logger, "Concept relationships", response)

    def test_get_concept_mappings(self, concept_by_code_api):
        """
        Test the get concept mappings by code endpoint with SNOMEDCT terminology and a code for diabetes in
        the sandbox project. This will call the termhub api and return the results
        """
        # SETUP
        code: str = "73211009"
        id_or_uri_label: str = "sandbox"
        terminology: str = "SNOMEDCT_US"
        headers: dict[str, str] = {"Authorization": f"Bearer {self.token}"}

        # ACT
        self.logger.info(f"  Getting {terminology} concept mappings for {code}...")
        # call signature: get_concept_mappings(id_or_uri_label, terminology, code, _request_timeout=None, _request_auth=None, _content_type=None, _headers=None, _host_index=0)
        response: ResultListConceptRelationship = concept_by_code_api.get_concept_mappings(
            self.project_id,
            terminology,
            code,
            _headers=headers,
        )

        # ASSERT
        assert response is not None, "ERROR: Response is None"
        log_sample(self.logger, "Concept mappings", response)
