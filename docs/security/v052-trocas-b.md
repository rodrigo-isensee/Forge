---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-trocas-b
commit: 3e29ba703c773be30a7ab82f55b2060b43a378a4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, trocas de texto dos testes, lotes 4, 6 e 7 (E900.795, PR 1959)

Aprovado, sem achado. As 203 trocas só acrescentam a falha quando o trecho não existe; o que cada teste prova é o mesmo da base.

afrouxamento real: não. Nenhum controle muda, nenhuma asserção sai e nenhum valor esperado muda; a troca sem efeito, que antes passava calada, agora derruba o teste.

- ci: 3e29ba703c773be30a7ab82f55b2060b43a378a4 verde

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; parecer pedido pelo brief, porque quatro dos módulos provam controles do Forge.

## Achados

## Sondas

## Detalhe dos achados
Nenhum.

## O que foi conferido
Base da comparação: ec310651ee0971145502711511a7781c49158944.

- **Escopo:** o diff toca 16 módulos em `tests/` e o fragmento `changelog.d/v052-trocas-b.md`; nada em `hooks/`, `bin/`, `scripts/`, `.github/`, `tests/config.json` ou `tests/catraca.py`.
- **Equivalência:** com cada chamada a `trocar` desfeita e a linha do `import` retirada, a árvore sintática dos 16 módulos é igual à da base. São 203 chamadas, e cada módulo ganhou um `import` do apoio.
- **Apoio:** `trocar` (`tests/trocar_texto.py:10`) recusa trecho vazio ou ausente e, fora isso, devolve o resultado do `str.replace` com os mesmos argumentos. O diff não toca esse arquivo.
- **Erro engolido:** nos 16 módulos, nenhuma chamada a `trocar` está escrita dentro de um `try` com `except`, de um `assertRaises` ou de um `suppress`.

| Módulo que prova controle | Trocas | Resultado |
|---|---|---|
| `tests/test_forge_pareceres.py` | 28 | Igual à base; seguem as variantes de veredito, branch, tipo e marca forjada |
| `tests/test_promover_homolog.py` | 26 | Igual à base; seguem as variantes de frontmatter e de parecer reprovado ou malformado |
| `tests/test_portao_diff_proprio.py` | 10 | Igual à base; seguem as variantes de linha alterada fora do diff próprio |
| `tests/test_conf_escopo.py` | 9 | Igual à base; seguem as variantes de pedido, branch, tipo e caminho |

- **Testes rodados aqui:** `tests/test_proximo.py` (44) e `tests/test_forge_pareceres.py` (250), verdes.
- **CI do head revisado** (run 52533015988): as 10 partes da suíte, a instalação e a mutação das specs do diff verdes; faltava só a etapa que espera o parecer.

## Limites
- A ausência do trecho não foi provocada em cada troca; a falha vem do código do apoio, lido aqui.
- A busca por erro engolido olha a chamada no próprio bloco, não a que chega por uma função auxiliar.
- Os outros 14 módulos não rodaram aqui; valem pelo CI.
- A develop avançou depois da base; a junção com ela não foi testada aqui.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do diff, comparação da árvore sintática e o CI. O `gitleaks` não está no ambiente: a varredura de segredos não foi rodada.
