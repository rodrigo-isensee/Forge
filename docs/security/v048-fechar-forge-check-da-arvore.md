---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-forge-check-da-arvore
commit: 64aa84357a55ec4324ef973e5d452fdaf115b1ee
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (FECHAR-USA-FORGE-CHECK-DA-ARVORE, volta 1, E14.114)

Volta por delta: 6037cc12..64aa8435 (commits 68a31ab9 e 64aa8435). A 1ª rodada (reprovado, A1-A3 bloqueantes, A4 recomendado) fica no git. `forge-check parecer delta` lido: no domínio, `bin/forge-fechar`, `tests/test_fechar.py`, `tests/test_fechar_check_da_arvore.py` e os dois `tests/mutantes/v048-fechar-forge-check-da-arvore*.json`; fora, só o fragmento do changelog. Releitura de `bin/forge-fechar:245-271` e `:476-488` e do uso de `$check` até o passo 1 (`:1873`): nenhum uso do binário antes da conferência (`:480-488`), que roda depois de `copia_da_develop` (`:386`, que já buscou a origin/develop no mesmo repositório).

As correções de segurança estão certas (A1-A4 corrigidos, sondas refeitas abaixo). O único bloqueante é o CI vermelho do head: o parecer só aprova com o CI do Revisar-sha verde.

Gatilhos: controle do fluxo de merge (portão de pareceres do passo 1 do `forge-fechar`), escolha de executável por caminho em `bin/`.

- ci: 64aa84357a55ec4324ef973e5d452fdaf115b1ee vermelho (suíte parte 1/5: `test_testes_tocados.MapaDoForgeCheck.test_mapa_lista_todo_modulo_que_usa_o_forge_check`; as partes 2-5, a instalação e a catraca passaram; a bateria (pareceres) espera parecer)

## Achados
- A5 (bloqueante) tests/test_fechar_check_da_arvore.py:3 · CI vermelho no head: a docstring nova cita `bin/forge-check` e o módulo falta no mapa `FORGE_CHECK` de `bin/forge-testes:160`; o teste estrutural acusa `faltam no mapa FORGE_CHECK: ['test_fechar_check_da_arvore']`. Incluir o módulo no mapa (ou tirar a citação literal).

## Estado dos achados anteriores
- A1 (bloqueante) corrigido: `bin/forge-fechar:483-487` exige `git hash-object --no-filters` do ao lado igual a `origin/develop:bin/forge-check`, senão `die` antes do passo 1; develop sem o arquivo também recusa (`:484`). Testes `test_s1_ao_lado_alterado_sem_commit_e_recusado_antes_do_passo_1` e `test_develop_sem_forge_check_recusa_o_ao_lado`; FCA-M6, M8 e M9 morrem.
- A2 (bloqueante) corrigido: `bin/forge-fechar:246-252` segue o link do próprio script (absoluto e relativo à pasta do link) até o arquivo real; `pwd -P` resolve as pastas intermediárias. Testes `test_s2_*` (dois); FCA-M4 e M5 morrem.
- A3 (bloqueante) corrigido: `bin/forge-fechar:482` recusa o ao lado que é link, com o alvo na mensagem (vai ao log). Teste `test_s3_ao_lado_que_e_link_para_fora_e_recusado_com_o_alvo_no_log`; FCA-M7 morre.
- A4 (recomendado) corrigido: testes da variável ignorada fora do modo de teste e do link quebrado (cai no PATH), mais um por S1-S3; o mixin `AmbienteFechar` (`tests/test_fechar.py:197`) deixa explícito o ambiente herdado.

## Sondas
- S1 · ao lado publicado na develop e depois trocado sem commit por script que anota "ao-lado-adulterado" · espera: recusa antes do passo 1 · obtido: rc 1, marcas [], log `recusado: o forge-check ao lado (...) difere do bin/forge-check da origin/develop`
- S2 · outra/forge-fechar link absoluto para fab/bin/forge-fechar, outra/forge-check executável · espera: usa fab/bin/forge-check · obtido: marcas ['ao-lado'], `forge-check usado: .../fab/bin/forge-check`
- S3 · fab/bin/forge-check link para fora/forge-check, com o mesmo conteúdo publicado · espera: recusa com o alvo no log · obtido: rc 1, marcas [], `é link para .../fora/forge-check`

## Verificações
- Sondas refeitas no head em pasta minha fora da árvore (subclasse de `CheckDaArvore`, sem `FORGE_FECHAR_TESTE`); provam as correções e nenhuma prova bloqueante novo. Variantes também corretas: S2 em cadeia (link absoluto para pasta-link com link relativo, cada pasta com o seu forge-check) chega à fab; S3 com link relativo dentro da própria pasta também é recusado.
- Os 13 testes de `tests/test_fechar_check_da_arvore.py` passam (rodados junto com as minhas 6 sondas: 19 OK).
- `forge-mutante` nos dois specs: FCA-M1..M10 morrem. `--cobertura --base origin/develop` ainda imprime `não coberto: bin/forge-fechar` (rc 0). Não é portão, e as condições novas de segurança (`:247`, `:249`, `:481-486`) têm mutante morto.
- Laço do `readlink` sem saída: não alcançável, porque o bash não abre um script por link em ciclo.
- Janela entre a conferência (`:486`) e a execução (`:1873`): quem consegue trocar o arquivo nesse meio também troca o próprio `forge-fechar`, que o bash lê aos poucos e tem a mesma janela desde FECHAR-NUNCA-AUTO. Vai como cartão da classe, não como achado do delta.

## Cartões (fora do delta, para o dono do `forge-fechar`)
- C1 · `bin/forge-fechar:366`, `:368`, `:957`: `catraca.py`, `promover-homolog.py` e `forge-copia` ainda saem de `dirname "${BASH_SOURCE[0]}"`, sem seguir o link do script; chamado por link, vêm da árvore do link e não da do arquivo conferido. Correção mínima: derivar os três de `${eu%/*}` (já resolvido). Anterior a este PR.
- C2 · conferir e executar a mesma cópia: rodar o forge-check (e o próprio forge-fechar) a partir de uma cópia do blob conferido em pasta 700 do usuário fecha a janela entre verificação e uso dos dois. Anterior a este PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática e sondas locais em repositório temporário; o diff não traz credencial, dependência nem workflow (`gitleaks` e `zizmor` não se aplicam).
