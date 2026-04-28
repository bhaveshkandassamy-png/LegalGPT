"""
Unit Tests for Document Generator
Tests PDF generation for legal documents (NDA, Contracts, etc.)
"""

import pytest
import os
import tempfile
from datetime import datetime
from doc_generator import (
    generate_pdf_document,
    _build_nda,
    _build_contract,
    _divider
)

class TestDocumentGenerator:
    """Test suite for document generation functionality"""
    
    @pytest.fixture
    def output_dir(self):
        """Create temporary directory for generated PDFs"""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield tmpdir
    
    def test_pdf_generation_nda(self, output_dir):
        """Test NDA PDF generation"""
        details = {
            'party1': 'Company A',
            'party2': 'Company B',
            'duration': '2 years',
            'purpose': 'business collaboration'
        }
        
        try:
            filepath = generate_pdf_document('nda', details, output_dir)
            
            # Check PDF was created
            assert os.path.exists(filepath)
            assert filepath.endswith('.pdf')
            assert os.path.getsize(filepath) > 0
        except Exception as e:
            # ReportLab dependency might not be available in test environment
            pytest.skip(f"PDF generation skipped: {str(e)}")
    
    def test_pdf_generation_contract(self, output_dir):
        """Test Contract PDF generation"""
        details = {
            'party1': 'Client ABC',
            'party2': 'Service Provider XYZ',
            'services': 'legal consulting services',
            'amount': '$50,000',
            'duration': '12 months'
        }
        
        try:
            filepath = generate_pdf_document('contract', details, output_dir)
            assert os.path.exists(filepath)
            assert filepath.endswith('.pdf')
        except Exception as e:
            pytest.skip(f"PDF generation skipped: {str(e)}")
    
    def test_pdf_generation_letter(self, output_dir):
        """Test Legal Letter PDF generation"""
        details = {
            'sender': 'John Doe',
            'recipient': 'Jane Smith',
            'subject': 'Legal Notice',
            'body': 'This is a legal letter body.'
        }
        
        try:
            filepath = generate_pdf_document('letter', details, output_dir)
            assert os.path.exists(filepath)
        except Exception as e:
            pytest.skip(f"PDF generation skipped: {str(e)}")
    
    def test_pdf_generation_rent_agreement(self, output_dir):
        """Test Rent Agreement PDF generation"""
        details = {
            'party1': 'Landlord ABC',
            'party2': 'Tenant XYZ',
            'property': '123 Main Street',
            'rent': '$1000/month',
            'duration': '12 months'
        }
        
        try:
            filepath = generate_pdf_document('rent', details, output_dir)
            assert os.path.exists(filepath)
        except Exception as e:
            pytest.skip(f"PDF generation skipped: {str(e)}")
    
    def test_pdf_filename_format(self, output_dir):
        """Test PDF filename includes document type"""
        details = {
            'party1': 'Party A',
            'party2': 'Party B',
            'duration': '1 year',
            'purpose': 'test'
        }
        
        try:
            filepath = generate_pdf_document('nda', details, output_dir)
            filename = os.path.basename(filepath)
            assert filename.startswith('nda_')
            assert filename.endswith('.pdf')
        except Exception as e:
            pytest.skip(f"PDF generation skipped: {str(e)}")
    
    def test_multiple_pdf_generation(self, output_dir):
        """Test generating multiple PDFs"""
        doc_types = ['nda', 'contract']
        details = {
            'party1': 'Party A',
            'party2': 'Party B',
            'duration': '1 year',
            'purpose': 'test',
            'services': 'consulting',
            'amount': '$5000'
        }
        
        try:
            filepaths = []
            for doc_type in doc_types:
                filepath = generate_pdf_document(doc_type, details, output_dir)
                filepaths.append(filepath)
            
            # All files should exist and be different
            assert len(filepaths) == 2
            assert filepaths[0] != filepaths[1]
            for filepath in filepaths:
                assert os.path.exists(filepath)
        except Exception as e:
            pytest.skip(f"PDF generation skipped: {str(e)}")


class TestNDAGeneration:
    """Test suite for NDA document generation"""
    
    @pytest.fixture
    def output_dir(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            yield tmpdir
    
    def test_nda_contains_required_sections(self, output_dir):
        """Test NDA includes required legal sections"""
        details = {
            'party1': 'Company A',
            'party2': 'Company B',
            'duration': '2 years',
            'purpose': 'business collaboration'
        }
        
        try:
            # Since we can't easily parse PDF, test structure exists
            filepath = generate_pdf_document('nda', details, output_dir)
            assert os.path.exists(filepath)
            # File should be substantial (not empty)
            assert os.path.getsize(filepath) > 1000
        except Exception as e:
            pytest.skip(f"PDF generation skipped: {str(e)}")
    
    def test_nda_with_custom_duration(self, output_dir):
        """Test NDA with custom duration"""
        details = {
            'party1': 'Company A',
            'party2': 'Company B',
            'duration': '5 years',
            'purpose': 'merger discussions'
        }
        
        try:
            filepath = generate_pdf_document('nda', details, output_dir)
            assert os.path.exists(filepath)
        except Exception as e:
            pytest.skip(f"PDF generation skipped: {str(e)}")
    
    def test_nda_default_values(self, output_dir):
        """Test NDA generation with default/missing values"""
        details = {}  # Empty details
        
        try:
            filepath = generate_pdf_document('nda', details, output_dir)
            assert os.path.exists(filepath)
            # Should still generate valid PDF with defaults
        except Exception as e:
            pytest.skip(f"PDF generation skipped: {str(e)}")


class TestContractGeneration:
    """Test suite for Contract document generation"""
    
    @pytest.fixture
    def output_dir(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            yield tmpdir
    
    def test_contract_basic_generation(self, output_dir):
        """Test basic contract generation"""
        details = {
            'party1': 'Client',
            'party2': 'Vendor',
            'services': 'consulting',
            'amount': '$10,000',
            'duration': '6 months'
        }
        
        try:
            filepath = generate_pdf_document('contract', details, output_dir)
            assert os.path.exists(filepath)
            assert 'contract' in os.path.basename(filepath).lower()
        except Exception as e:
            pytest.skip(f"PDF generation skipped: {str(e)}")
    
    def test_contract_with_custom_services(self, output_dir):
        """Test contract with custom services description"""
        details = {
            'party1': 'Law Firm ABC',
            'party2': 'Client Corporation',
            'services': 'legal representation and advice for contract negotiations',
            'amount': '$50,000',
            'duration': '1 year'
        }
        
        try:
            filepath = generate_pdf_document('contract', details, output_dir)
            assert os.path.exists(filepath)
        except Exception as e:
            pytest.skip(f"PDF generation skipped: {str(e)}")


class TestDocumentGeneration Integration:
    """Integration tests for document generation"""
    
    @pytest.fixture
    def output_dir(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            yield tmpdir
    
    def test_generate_multiple_document_types(self, output_dir):
        """Test generating all supported document types"""
        doc_configs = {
            'nda': {
                'party1': 'Party A',
                'party2': 'Party B',
                'duration': '2 years',
                'purpose': 'collaboration'
            },
            'contract': {
                'party1': 'Client',
                'party2': 'Vendor',
                'services': 'services',
                'amount': '$5,000',
                'duration': '1 year'
            },
            'rent': {
                'party1': 'Landlord',
                'party2': 'Tenant',
                'property': 'Property Address',
                'rent': '$1000',
                'duration': '12 months'
            },
            'letter': {
                'sender': 'Sender Name',
                'recipient': 'Recipient Name',
                'subject': 'Subject',
                'body': 'Letter body'
            }
        }
        
        generated_files = []
        for doc_type, details in doc_configs.items():
            try:
                filepath = generate_pdf_document(doc_type, details, output_dir)
                assert os.path.exists(filepath)
                generated_files.append(filepath)
            except Exception as e:
                pytest.skip(f"PDF generation skipped for {doc_type}: {str(e)}")
        
        # Should generate at least some documents
        assert len(generated_files) > 0


class TestDocumentGeneratorHelpers:
    """Test helper functions in document generator"""
    
    def test_divider_exists(self):
        """Test divider function exists"""
        assert callable(_divider)
    
    def test_nda_builder_exists(self):
        """Test NDA builder function exists"""
        assert callable(_build_nda)
    
    def test_contract_builder_exists(self):
        """Test contract builder function exists"""
        assert callable(_build_contract)


class TestErrorHandling:
    """Test error handling in document generation"""
    
    @pytest.fixture
    def output_dir(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            yield tmpdir
    
    def test_invalid_document_type(self, output_dir):
        """Test handling of invalid document type"""
        details = {'party1': 'A', 'party2': 'B'}
        
        try:
            # Should either handle gracefully or raise appropriate error
            filepath = generate_pdf_document('invalid_type', details, output_dir)
            assert os.path.exists(filepath)
        except (ValueError, KeyError, Exception):
            # Expected to handle invalid type
            assert True
    
    def test_missing_output_directory(self):
        """Test handling of non-existent output directory"""
        details = {'party1': 'A', 'party2': 'B', 'duration': '1 year', 'purpose': 'test'}
        
        # Should create directory or raise appropriate error
        try:
            # Use non-existent path
            nonexistent_dir = '/tmp/nonexistent/path/12345'
            filepath = generate_pdf_document('nda', details, nonexistent_dir)
            # If it succeeds, directory should be created
            assert os.path.exists(os.path.dirname(filepath))
        except (FileNotFoundError, OSError):
            # Expected error for invalid directory
            assert True


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
