from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import IntEnum


def _exige_decimal(entidade: str, **campos: Decimal) -> None:
    for nome, valor in campos.items():
        if not isinstance(valor, Decimal):
            raise TypeError(
                f"{entidade}.{nome} deve ser Decimal, recebeu {type(valor).__name__}"
            )
        if not valor.is_finite():
            raise ValueError(f"{entidade}.{nome} deve ser finito")


def _exige_texto(entidade: str, **campos: str) -> None:
    for nome, valor in campos.items():
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"{entidade}.{nome} não pode ser vazio")


class TipoLoja(IntEnum):
    LOJA_OFICIAL = 1
    LOJA_PREFERIDA = 2
    LOJA_MAIS_PREFERENCIAL = 4



# modelos que representam o produto e a oferta; só validam invariantes, sem regra de negócio
@dataclass(frozen=True)
class Produto:
    item_id: str
    nome: str
    preco: Decimal
    preco_min: Decimal
    preco_max: Decimal
    nota: Decimal
    vendas: int
    link_produto: str
    imagem_url: str
    categorias_id: tuple[str, ...]
    loja_id: str
    loja_nome: str
    tipos_loja: tuple[int, ...]


    def __post_init__(self):
        _exige_texto(
            "Produto",
            item_id=self.item_id,
            nome=self.nome,
            link_produto=self.link_produto,
            loja_id=self.loja_id,
        )
        _exige_decimal(
            "Produto",
            preco=self.preco,
            preco_min=self.preco_min,
            preco_max=self.preco_max,
            nota=self.nota,
        )
        if self.preco < 0 or self.preco_min < 0:
            raise ValueError("Produto: preços não podem ser negativos")
        if self.preco_min > self.preco_max:
            raise ValueError("Produto.preco_min não pode ser maior que preco_max")
        if not Decimal("0") <= self.nota <= Decimal("5"):
            raise ValueError("Produto.nota deve estar entre 0 e 5")
        if isinstance(self.vendas, bool) or not isinstance(self.vendas, int):
            raise TypeError("Produto.vendas deve ser int")
        if self.vendas < 0:
            raise ValueError("Produto.vendas não pode ser negativo")
        if isinstance(self.categorias_id, (str, bytes)) or not all(
            isinstance(c, str) for c in self.categorias_id
        ):
            raise TypeError("Produto.categorias_id deve ser sequência de str")

        
        # validação de tipos_loja: deve ser uma sequência de inteiros
        if isinstance(self.tipos_loja, (str, bytes)) or not isinstance(self.tipos_loja, (list, tuple)):
            raise TypeError("Produto.tipos_loja deve ser uma sequência de inteiros")

        if not all(
            isinstance(codigo, int) and not isinstance(codigo, bool)
            and codigo > 0
            for codigo in self.tipos_loja
        ):
            raise TypeError(
                "Produto.tipos_loja deve ser uma lista ou tupla de inteiros"
            )

        object.__setattr__(self, "tipos_loja", tuple(self.tipos_loja))
        # normaliza para tupla: mantém o modelo imutável de fato
        object.__setattr__(self, "categorias_id", tuple(self.categorias_id))

        @property
        def tipos_lojas_desconhecidas(self) -> tuple[int, ...]:
            conhecidos = {tipo.value for tipo in TipoLoja}
        
            return tuple(
                codigo
                for codigo in self.tipos_loja
                if codigo not in conhecidos
            )

@dataclass(frozen=True)
class Comissoes:
    valor: Decimal
    taxa_total: Decimal
    taxa_vendedor: Decimal
    taxa_shopee: Decimal
    taxa_app_existente: Decimal
    taxa_app_novo: Decimal
    taxa_web_existente: Decimal
    taxa_web_novo: Decimal

    def __post_init__(self):
        _exige_decimal(
            "Comissoes",
            valor=self.valor,
            taxa_total=self.taxa_total,
            taxa_vendedor=self.taxa_vendedor,
            taxa_shopee=self.taxa_shopee,
            taxa_app_existente=self.taxa_app_existente,
            taxa_app_novo=self.taxa_app_novo,
            taxa_web_existente=self.taxa_web_existente,
            taxa_web_novo=self.taxa_web_novo,
        )
        if self.valor < 0:
            raise ValueError("Comissoes.valor não pode ser negativo")

        campos_taxa = (
            "taxa_total",
            "taxa_vendedor",
            "taxa_shopee",
            "taxa_app_existente",
            "taxa_app_novo",
            "taxa_web_existente",
            "taxa_web_novo",
        )

        for campo in campos_taxa:
            taxa = getattr(self, campo)

            if not Decimal("0") <= taxa <= Decimal("1"):
                raise ValueError(f"Comissoes.{campo} deve estar entre 0 e 1")

@dataclass(frozen=True)
class Oferta:
    produto: Produto
    desconto_percentual: Decimal
    link_oferta: str
    comissoes : Comissoes
    inicio_vigencia: datetime
    fim_vigencia: datetime

    def __post_init__(self):
        if not isinstance(self.produto, Produto):
            raise TypeError("Oferta.produto deve ser Produto")
        _exige_texto("Oferta", link_oferta=self.link_oferta)
        _exige_decimal(
            "Oferta",
            desconto_percentual=self.desconto_percentual,
        )
        if not Decimal("0") <= self.desconto_percentual <= Decimal("100"):
            raise ValueError("Oferta.desconto_percentual deve estar entre 0 e 100")
        if self.comissoes.valor < 0:
            raise ValueError("Oferta: comissão não pode ser negativa")
        for nome in ("inicio_vigencia", "fim_vigencia"):
            valor = getattr(self, nome)
            if not isinstance(valor, datetime):
                raise TypeError(f"Oferta.{nome} deve ser datetime")
            if valor.tzinfo is None or valor.utcoffset() is None:
                raise ValueError(f"Oferta.{nome} deve ter timezone")
        if self.inicio_vigencia >= self.fim_vigencia:
            raise ValueError("Oferta.inicio_vigencia deve ser anterior a fim_vigencia")





