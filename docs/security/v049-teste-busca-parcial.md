---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-busca-parcial
commit: c66b9daab66f7e6bb392db9f7a462a13228180df
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (SIMPLIFICA-MUTANTES, PR 1663, E1.3388)

Escopo: o diff `11c37902..c66b9daa` (um commit): `tests/test_forge_dono.py` (+23), `tests/mutantes/v049-teste-busca-parcial.json` (novo) e o fragmento `changelog.d/v049-teste-busca-parcial.md`. `bin/`, `hooks/`, `docs/`, `.github/` e `tests/config.json` intocados.

## Gatilhos
Gatilhos: nenhum

## Achados
- A1 (recomendado) bin/forge_dono.py:758 · não explorável: ordens acima do teto (hooks/ordens.py:67) voltam como ausentes, sem aviso de busca parcial; as ordens só geram aviso, nunca bloqueio. Reproduzido com 65565 bytes. Já existia, fora deste diff: cartão.

## Sondas

## Detalhe dos achados
**Afrouxamento: não há.** O diff só acrescenta dois testes; nenhuma asserção existente mudou, sem `skip` nem variável de ambiente.

**Falha de leitura escondida como sucesso: não.** Nos ramos testados a pergunta segue, por desenho (`bin/forge_dono.py:742`), e o aviso é exigido por igualdade da lista inteira:
- Quadro (`tests/test_forge_dono.py:1175`): `OSError` só no `KANBAN.md`; exige o aviso exato e que a decisão vigente de `#1046` ainda bloqueie, com o arquivo do pedido inalterado (`bloqueada`, `:1065`).
- Ordens (`:1188`): `OSError` e `ImportError` em subcasos; exige o aviso exato e que a ref lida do quadro ainda bloqueie. A falha simulada é a do carregamento real (`import ordens` dentro de `_ordens`).

**Mutantes:** as três trocas da spec morreram no CI (`bin/forge_dono.py:750`, `:759` e `:760`): sem o ramo, ou sem o `ImportError`, o teste cai.

**A1** (informativa, esforço P, dono: o agente de backend da stack): `ler_ordens` devolve `None` acima do teto e `_ordens` o troca por vazio; perde-se só um aviso. Não há caminho de ataque com ganho: o bloqueio pela decisão vigente não depende das ordens. Correção mínima: avisar busca parcial quando o arquivo existe e não foi lido.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head `c66b9daa`: run 51114999165 success, com só `bateria (espera parecer)` pendente. Local: a classe `BuscaAntesDePerguntar`, 19 testes OK. `gitleaks` ausente no PATH (lacuna; o diff, lido inteiro, não tem segredo).
