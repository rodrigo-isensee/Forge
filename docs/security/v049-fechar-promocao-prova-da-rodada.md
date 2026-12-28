---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-promocao-prova-da-rodada
commit: 7171db7a7449c3f9d126f608a0cc570c060d0b66
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049, PR 1889 (E1.4199, a prova da rodada no P6)

Gatilhos: controles do Forge (o leitor dos checks exigidos antes do merge na homolog), CI e workflow (leitura das rodadas e dos PRs por API)

afrouxamento real: não. O P6 passa a exigir mais do que antes (a rodada do PR e a releitura da base e do head) e nada que ele recusava passa a ser aceito. O defeito do A1 já existia; o PR não o cria, só não o fecha.

## Resultado
Reprovado por um defeito: o check verde de outra rodada já não prova o exigido sozinho, mas ainda apaga da conta o vermelho mais novo do próprio PR, e a promoção mescla.

| Ataque do brief | Resultado |
|---|---|
| Verde de push, de disparo manual ou de suíte sem rodada do PR | para (`tests/test_fechar_checks_do_head.py`, `test_verde_sem_rodada_do_pr_de_promocao_para`) |
| Verde de outro PR ou de outro ramo no mesmo commit | para (o mesmo teste e `test_segundo_pr_do_ramo_no_mesmo_sha_para`) |
| Verde alheio com o check do PR ainda rodando | espera e para (`test_verde_de_fora_nao_cobre_o_do_pr_rodando`) |
| Verde alheio mais novo que o vermelho ou o cancelado do PR, com um verde velho do PR | **mescla** (A1; S1 e S2) |
| Rodada do próprio PR feita contra outra base, antes de ele ir para a homolog | pode contar (A2; não provado) |
| PR trocado de base ou de head durante a espera | para (`test_pr_que_mudou_de_base_ou_de_head_ou_ilegivel_nao_mescla`) |
| Leitura das rodadas, dos PRs ou do PR que falha | para (o mesmo teste e `test_leitura_da_prova_que_falha_para`) |

## Achados
- A1 (bloqueante) bin/forge-fechar:1509 · reproduzido (S1, S2): o descarte da execução superada roda antes do filtro da rodada; o verde alheio mais novo tira da conta o failure (com o P3 cancelado) ou o cancelled do PR, sobra um verde velho do PR, e o P6 mescla. Dono: autor do PR.
- A2 (recomendado) bin/forge-fechar:1495 · não explorável: a base da rodada é a atual do PR, não a de quando ela rodou. PR aberto contra outra base e levado à homolog manteria a bateria velha. Lido no código, sem prova na plataforma; a catraca roda de novo na troca de base. Dono: tech-lead.

## Sondas
- S1 · bateria do head: id 11 success (rodada do PR), id 20 failure (outra rodada do PR), id 30 success (suíte sem rodada do PR); CI do push da marca cancelled · espera: rc 1, sem merge · obtido: rc 0, 1 merge
- S2 · bateria do head: id 11 success (rodada do PR), id 20 cancelled (outra rodada do PR), id 30 success (suíte sem rodada do PR); CI do push da marca verde · espera: rc 1, sem merge · obtido: rc 0, 1 merge

## Detalhe dos achados
**A1.** Severidade: média. Esforço: P.
- Evidência: em `bin/forge-fechar:1505-1512`, `novo` guarda o success ou skipped de id maior de cada nome, de qualquer suíte, e tira a execução anterior. Só depois, em `:1513-1514`, `exig` fica com as suítes do PR. O vermelho do PR já saiu, e o laço dos demais check-runs (FECHAR-NUNCA-AUTO) também não o vê.
- Controle: sem o verde alheio, a mesma entrada para com "terminou em failure na execução mais recente". Com o verde alheio e o P3 verde, o failure também para. O verde de fora é, portanto, o que decide.
- Caminho: quem tem escrita no repositório, ou o próprio time por engano. O PR de promoção tem duas rodadas (reabrir o PR cria outra da bateria; editar ou rotular cria outra da catraca), a mais nova falha, e um disparo manual ou um PR de outro ramo dá verde no mesmo commit. O ganho é levar à homolog uma versão cuja última rodada do PR reprovou. O P3 cancelado é caso real, registrado no comentário da função.
- Correção mínima: calcular `exig` primeiro, filtrando `runs` pelas suítes provadas, e aplicar a esse conjunto o seu próprio descarte da superada; o descarte sobre todos os `runs` fica só para os demais check-runs. Testei isso numa cópia descartável: S1 e S2 passam a parar, e seguem verdes `test_rodada_do_pr_de_promocao_mescla` e `test_push_cancelado_so_segue_com_os_verdes_do_pr`. Faltam os dois casos como teste e um mutante que volte a ordem. A função é a mesma do passo 6, que recebe a correção junto.

**A2.** Severidade: baixa. Esforço: P.
- Evidência: o filtro usa `pull_requests[]`, que reflete os PRs na hora da leitura (comentário em `bin/forge-fechar:1497`). O `ci.yml` aceita PR contra qualquer base e não reage a `edited` (`.github/workflows/ci.yml:26`), e os passos próprios da homolog só rodam com essa base (`:627`).
- Por que não bloqueia: exige escrita no repositório e preparo do PR antes do P5, o P1 confere o par e a ancestralidade, e a catraca reage a `edited` (`.github/workflows/catraca.yml:8`).
- Correção sugerida: parar no P6 se o PR tem evento de troca de base.

## Risco que resta: a janela entre a releitura e o merge
Aceitável, sem achado. São segundos entre `bin/forge-fechar:2173` e o merge, contra a espera inteira de antes. O head fica preso por `--match-head-commit`; a base não. Explorar pede escrita no repositório e acerto do instante. O conteúdo que entraria é sempre o commit da marca, já na develop, e a conferência de depois (`:2187-2189`) acusa a base errada, embora não desfaça o merge. O passo 6 convive com a mesma janela.

## Riscos aceitos e ferramentas
Nenhum risco aceito pelo usuário foi pedido nem usado.
- CI do head `7171db7a` lido por `gh pr checks 1889`: tudo concluído e verde, com a suíte, a instalação e a mutação das duas specs; só `bateria (espera parecer)` está pendente.
- Rodei localmente só `tests/test_fechar_checks_do_head.py` (38 testes, OK) e as sondas com o `gh` falso dos testes, sem rede. Na API, só leitura.
- Não verificado: nenhuma promoção real rodou com este código. Em PRs abertos contra a develop, a plataforma preenche `pull_requests[]`; não havia PR de promoção aberto para conferir.
- Faltam no PATH, e não instalei: `gitleaks`, `actionlint` e `zizmor`. O diff não toca workflow nem segredo.
