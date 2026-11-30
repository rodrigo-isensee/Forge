---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-mutante-m5-troca-unica
commit: 45fd575ddfd90a0bb418c73337eafe5c8e5520fd
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (E14.739, PR 1056, 1ª rodada)

Gatilhos: controle do Forge (spec de mutante lida pela catraca da promoção)

Escopo lido: `tests/mutantes/v0480-fechar-limpar-clone.json` e `changelog.d/v048-mutante-m5-troca-unica.md` (diff `develop...45fd575d`); as duas guardas `lida` em `bin/forge-fechar:737` e `:768`; `por_que_nao_cobre` do `bin/forge-mutante` da main (24d716b5) e da homolog (cd02d1db).

O conteúdo está correto. A troca não afrouxa nada: o M5 antigo (as duas trocas juntas) virou M5 e M5-2, cada um com uma troca só e o teste que o mata. A guarda de cada função passa a ser provada sozinha, o que é mais estrito que o par. O teste antigo do M5 continua na suíte. O forge-mutante da main e o da homolog leem a spec nova sem exceção e matam 8 de 8 mutantes. A falha da spec antiga (AttributeError da main) foi reproduzida e some no head.

O que impede a aprovação é o CI. A `catraca (conferência)` do head está vermelha (R-CONTRIB: faltam as seções "Projeto de origem" e "Como medir" no corpo do PR) e a suíte ainda está pendente. Pelo brief, esse estado não aprova. A correção fica no corpo do PR, não no código. Na volta, a revalidação por delta é trivial se o código não mudar.

## Achados
- A1 (bloqueante) .github/pull_request_template.md:1 · PR 1056 sem "Projeto de origem" e "Como medir" no corpo: a catraca (conferência) do head c46bb60f cai por R-CONTRIB e o CI não está verde; preencher as duas seções (20+ caracteres cada) e rodar o CI de novo até ficar verde.

## Sondas

## Detalhe dos achados
A1: evidência no log do job `catraca (conferência)` da execução 46429706772, com as duas linhas R-CONTRIB e o exit 1. O corpo do PR só tem Objetivo, O que mudou, Como testar e Riscos. Não há caminho de ataque: é um requisito de processo cujo portão está vermelho. Severidade baixa, esforço P, dono tech-lead (autor do PR). Correção mínima: editar o corpo do PR com as duas seções do modelo (`.github/pull_request_template.md:1` e `:10`) e esperar o CI do head inteiro verde.

Provas do conteúdo (rodadas na cópia de revisão, head 45fd575d):
- `bin/forge-mutante --ids M5,M5-2 tests/mutantes/v0480-fechar-limpar-clone.json` dá `M5 · morreu · bin/forge-fechar:768` e `M5-2 · morreu · bin/forge-fechar:737`.
- O forge-mutante da main e o da homolog, com a spec inteira, dão 8 de 8 `morreu`.
- `por_que_nao_cobre` da main, sobre cada mutante da spec: na develop f8e02d1d dá `M5 AttributeError 'list' object has no attribute 'encode'` (6 de 7); no head, 8 de 8 sem exceção. O resultado da homolog é o mesmo.
- O M5 antigo, rodado na develop, dá `morreu · :768 (par com :737)`. Os dois novos cobrem as mesmas duas guardas, agora uma por mutante.
- Os testes `test_head_mesclado_que_esta_copia_nao_le_e_buscado_e_o_clone_ancestral_sai`, `LimparAntigos.test_commit_enviado_por_outra_copia_sai` e o antigo `test_commit_que_a_origin_tem_com_ref_velha_no_clone_e_apagado` passam no código sem mutação (3 OK).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: o forge-mutante do head, da main e da homolog, os testes unitários e uma sonda de leitura sobre o `por_que_nao_cobre` da main. Não foi usada varredura de segredos nem de workflow, porque o diff não toca workflow, dependência nem configuração.
