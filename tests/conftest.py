import pytest
from datetime import datetime, timezone
from decimal import Decimal
from src.processor.modelos import Oferta, Produto, TipoLoja, Comissoes


@pytest.fixture
def produto_base():
    """Produto válido nos limites mínimos definidos para qualidade."""
    return Produto(
        item_id="123",
        nome="Produto Teste",
        preco=Decimal("100.0"),
        preco_min=Decimal("90.0"),
        preco_max=Decimal("120.0"),
        nota=Decimal("4.5"),
        vendas=250,
        link_produto="https://exemplo.com/produto",
        imagem_url="https://exemplo.com/imagem.jpg",
        categorias_id=("100190", ),
        tipos_loja=(TipoLoja.LOJA_OFICIAL.value,),
        loja_id="456",
        loja_nome="Loja Teste"
    )

@pytest.fixture
def comissoes_base():
    return Comissoes(
        valor=Decimal("13.00"),
        taxa_total=Decimal("0.13"),
        taxa_vendedor=Decimal("0.10"),
        taxa_shopee=Decimal("0.03"),
        taxa_app_existente=Decimal("0.13"),
        taxa_app_novo=Decimal("0.13"),
        taxa_web_existente=Decimal("0.13"),
        taxa_web_novo=Decimal("0.13"),
    )

@pytest.fixture
def oferta_base(produto_base, comissoes_base):
    """Oferta válida no limite mínimo de desconto configurado."""
    return Oferta(
        produto=produto_base,
        comissoes=comissoes_base,
        desconto_percentual=Decimal("35.0"),
        link_oferta="https://exemplo.com/oferta",
        inicio_vigencia=datetime(2026, 9, 1, tzinfo=timezone.utc),
        fim_vigencia=datetime(2026, 9, 30, 23, 59, 59, tzinfo=timezone.utc),
    )



@pytest.fixture
def config_filtros():
    """Recorte do config.yaml utilizado pelas regras de filtragem."""
    return {
        "filtros": {
            "preco": {
                "min": Decimal("60.00"),
                "max": Decimal("2500.00"),
                "desconto_minimo_percentual": Decimal("35.0"),
            },
            "qualidade": {
                "nota_minima": Decimal("4.5"),
                "vendas_minimas": 250,
            },
        }
    }


@pytest.fixture
def config_categorias():
    """Recorte de shopee.categorias do config.yaml."""
    return [
        {"nome": "Cozinha", "ids_api": ["100", "101"]},
        {"nome": "Eletrônicos", "ids_api": [200]},
    ]


@pytest.fixture
def agora():
    """Relógio fixo, dentro da vigência de oferta_base."""
    return datetime(2026, 9, 15, 12, 0, tzinfo=timezone.utc)
