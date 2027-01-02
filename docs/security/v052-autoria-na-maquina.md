---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-autoria-na-maquina
commit: 1bc7484413ab36684a9ef65377d938a0525a5d9a
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, registro de autoria na pasta da máquina (E900.1776, PR 2089)

Revalidação por delta, de 3995e39678f4f9062dc70c9a371877c7ae768e9e a 1bc7484413ab36684a9ef65377d938a0525a5d9a: 6 commits, 12 arquivos, todos lidos. Os bloqueantes estão resolvidos e não há achado novo.

Gatilhos: controles do Forge (`hooks/conformidade.py`, `hooks/_autoria.py`, `bin/forge-check`)

## Achados

## Sondas

## Detalhe dos achados
**Estado dos bloqueantes**
- A1 fechado: `tests/test_origin_com_e_sem_git.py:32` só aceita os dois arquivos certos, exige a mesma quantidade nos dois e no máximo um registro novo em cada. Dois registros no mesmo lugar reprovam. Verde na cópia local e no CI.
- A2 fechado: `bin/forge-testes:271` traz `test_autoria_maquina` na lista dos hooks. `test_todo_arquivo_lido_por_um_modulo_roda_esse_modulo` verde na cópia local e no CI.
- Prazo vencido antes do registro (A3 do review) fechado: `hooks/conformidade.py:5339` recusa com a causa. Com um `git` de 20 s e o corte de 10 s do cliente, o hook saiu com 2 em 3,0 a 3,6 s na cópia principal do projeto, numa worktree dela e num clone em `.forge/wt`. No clone da área o registro não depende do `git`: foi gravado, com saída 0.
- A recomendação entregue fora deste arquivo na rodada anterior: resolvida.

**O resto do delta**
- Nenhuma mudança fora do que a volta pediu. As duas specs de mutação existentes só acompanham as linhas mudadas, com a mesma guarda.
- O registro entra na lista do arquivo antigo antes da tentativa na máquina (`registrar`, em `hooks/conformidade.py`): o prazo vencido na máquina não o tira de lá.
- `gravar`, em `hooks/_autoria.py`, só devolve sucesso com a linha inteira escrita; a escrita parcial conta como falha, e o hook recusa.
- Nos testes, a espera da trava é alongada só onde o caso mede a própria espera ou o prazo; a única asserção trocada é a do A1, por uma conferência de cada lugar.

**Catraca:** acusa os dois testes trocados, já avaliados na rodada anterior, e avisa de três arquivos protegidos (`bin/forge-check`, `hooks/_autoria.py` e `hooks/conformidade.py`). Nada mais. Afrouxamento real: não. Os testes que entraram no lugar cobrem a mesma regra com o módulo em uso. O delta acrescenta a recusa do prazo vencido; na espera vencida da trava, o registro passa a ser gravado, em vez de faltar.

**Provas:** 54 testes do item verdes na cópia local. Suíte, instalação e mutação das specs do diff: verdes no CI do head.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sem ferramenta faltando para este delta; suíte e mutação são as do CI.

## Rodada anterior (E900.1704, 2027-01-01, commit 3995e39678f4f9062dc70c9a371877c7ae768e9e, reprovado)
O controle faz o que promete. A reprovação vem da suíte do CI, vermelha em dois módulos de teste que não acompanharam a mudança (A1 e A2); nenhum dos dois é falha do controle.

**Achados de então**
- A1, bloqueante, tests/test_origin_com_e_sem_git.py:31: a conferência aceita um registro só, e agora o hook grava dois (pasta de controle e máquina): 3 testes falham no CI (parte 10/10) e na cópia local. Corrigir: contar cada lugar em separado, no máximo um em cada
- A2, bloqueante, bin/forge-testes:271: o mapa não roda `test_autoria_maquina` quando `hooks/conformidade.py` muda, e o teste trocado passou a ler esse arquivo: `test_todo_arquivo_lido_por_um_modulo_roda_esse_modulo` falha no CI (parte 2/10) e na cópia local. Corrigir: pôr o módulo nessa lista

**Sondas de então**
- S1: `python3 -m unittest -q tests.test_origin_com_e_sem_git`; espera: 4 testes verdes; obtido: failures=8 em 3 testes, "2 not less than or equal to 1"
- S2: `python3 -m unittest -q tests.test_testes_tocados.MapaCobreOQueOsTestesLeem.test_todo_arquivo_lido_por_um_modulo_roda_esse_modulo`; espera: verde; obtido: failures=1, módulo `test_autoria_maquina`, caminho `hooks/conformidade.py`

**A1 e A2:** sem caminho de ataque; bloqueiam porque a suíte do head está vermelha. Esforço P, dono: o autor da branch. Na correção do A1, não basta trocar o limite de 1 para 2 no total: dois registros no mesmo lugar passariam.

**O que foi provado, com registro, casa, repositório e GitHub de mentira**
- Casos A1 e A3 da análise de origem: recusados, sem gravação no GitHub, no clone da área e na cópia principal de um projeto.
- Caso A2 dela, o parecer legítimo: publica no clone da área. Na cópia principal do projeto passa pela conferência de autoria; a publicação ali para depois, na conferência do repositório do PR, porque o `origin` da sonda é outro.
- Base gravada pelo hook e base lida pelo publicar: iguais no clone da área, na worktree dele, na cópia principal, na worktree do projeto, no clone em `.forge/wt`, na sessão aberta na worktree e no projeto aberto por link.
- Ambiente do terminal: com `HOME`, `FORGE_MAQUINA`, `GIT_DIR`, `GIT_COMMON_DIR`, `GIT_WORK_TREE`, `CLAUDE_PROJECT_DIR`, `XDG_CONFIG_HOME`, `USER` e `LOGNAME` apontados para outro lugar, um de cada vez, o publicar segue recusando. A casa vem do usuário do processo (`hooks/_autoria.py:50`).
- Os 21 testes de `tests/test_autoria_na_maquina.py`: verdes na cópia local.

**Testes trocados**
- `test_nenhum_outro_arquivo_usa_o_modulo`: afrouxamento real: não. Ele mesmo mandava trocá-lo no primeiro uso; o novo só aceita o hook gravando e o `forge-check` lendo, e reprova qualquer outro arquivo de `hooks/` e `bin/` que cite o módulo.
- `test_autoria_clone_parecer_nao_utf8_nao_grava`: afrouxamento real: não. A saída 0 do hook segue conferida; o texto ilegível agora entra sem hash, o que não casa com texto nenhum, e dois testes novos provam que ele não publica e que derruba o aprovado anterior.

**Catraca:** acusa só os dois testes trocados e os dois arquivos protegidos; nenhuma outra violação.

**Textos públicos:** título, corpo e fragmento descrevem o comportamento, sem caminho de uso. O commit 7d30d66fd não traz segredo nem dado que dê acesso; não há motivo para reescrever o histórico.

**Riscos e ferramentas de então:** nenhum risco aceito. Uma recomendação de severidade baixa foi entregue a quem coordena a rodada, fora deste arquivo. Suíte e mutação: as do CI no head; a mutação das specs do diff está verde.
