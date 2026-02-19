"""
Management command to seed sample data for the interview challenge.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from task_app.models import Document, DocumentType, Transaction, Conversation
from datetime import datetime, timedelta
from decimal import Decimal
import random


class Command(BaseCommand):
    help = 'Seed sample data for the interview challenge'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')

        # Create test user
        user, created = User.objects.get_or_create(
            username='testuser',
            defaults={
                'email': 'test@example.com',
                'first_name': 'Test',
                'last_name': 'User',
            }
        )
        if created:
            user.set_password('testpass123')
            user.save()
            self.stdout.write(f'Created user: testuser / testpass123')

        # Create additional users for assignees
        assignees = []
        for i, name in enumerate(['Alice Smith', 'Bob Johnson', 'Carol Williams', 'David Brown']):
            first, last = name.split()
            u, _ = User.objects.get_or_create(
                username=name.lower().replace(' ', '.'),
                defaults={
                    'first_name': first,
                    'last_name': last,
                    'email': f'{name.lower().replace(" ", ".")}@example.com'
                }
            )
            if _:
                u.set_password('password123')
                u.save()
            assignees.append(u)
        self.stdout.write(f'Created {len(assignees)} assignee users')

        # Sample counterparties
        counterparties = [
            'Acme Corp', 'Global Industries', 'Tech Solutions Ltd',
            'Prime Suppliers', 'Metro Distributors', 'Star Enterprises',
            'Alpha Manufacturing', 'Beta Services', 'Gamma Logistics',
            'Delta Trading', 'Epsilon Holdings', 'Zeta Imports'
        ]

        # Create sample documents
        documents_created = 0
        for i in range(50):
            doc_type = random.choice([
                DocumentType.PURCHASE_ORDER,
                DocumentType.INVOICE,
                DocumentType.QUOTATION,
            ])

            prefix_map = {
                DocumentType.PURCHASE_ORDER: 'PO',
                DocumentType.INVOICE: 'INV',
                DocumentType.QUOTATION: 'QT',
                DocumentType.CREDIT_NOTE: 'CN',
                DocumentType.DEBIT_NOTE: 'DN',
            }

            doc, created = Document.objects.get_or_create(
                document_number=f'{prefix_map[doc_type]}-2024-{str(i+1).zfill(4)}',
                defaults={
                    'document_type': doc_type,
                    'title': f'{prefix_map[doc_type]} for {random.choice(["Office Supplies", "IT Equipment", "Raw Materials", "Services", "Consulting", "Maintenance"])}',
                    'counterparty_name': random.choice(counterparties),
                    'amount': Decimal(random.randint(1000, 100000)),
                    'created_by': user,
                    'created_at': datetime.now() - timedelta(days=random.randint(0, 90)),
                }
            )
            if created:
                documents_created += 1

        self.stdout.write(f'Created {documents_created} documents')

        # Create some transactions with conversations
        for i in range(10):
            doc = Document.objects.order_by('?').first()
            txn, created = Transaction.objects.get_or_create(
                name=f'Transaction for {doc.document_number}',
                defaults={
                    'initiator_document': doc,
                    'created_by': user,
                }
            )
            if created:
                Conversation.objects.create(
                    transaction=txn,
                    conversation_type='general',
                    details=f'Discussion for {doc.document_number}',
                    created_by=user,
                )

        self.stdout.write(self.style.SUCCESS('Sample data created successfully!'))
        self.stdout.write('Login credentials: testuser / testpass123')
