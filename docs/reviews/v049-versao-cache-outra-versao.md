---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-versao-cache-outra-versao
commit: f692b0a9dc30b74983b53452b9ecce303dc65884
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049 (PR 1659, cache de versão gravado por outra versão do plugin)

Etapa E1.3342, sobre a entrega E1.3319 (o que restava do PR-1d, ataque V1.5). Base `develop` em 5a6daa60932a9609f83982c5ba31208f1f7e1008; head revisado f692b0a9dc30b74983b53452b9ecce303dc65884 (3 commits).

## Achados
- A1 (recomendado) bin/forge-check:13647 · Ruído evitável: com `versao_em_tupla(minha) >= ultima` antes da comparação de `atual` (:13644), quem atualizou no mesmo dia até a `ultima` do cache sai calado. Reproduzido: 1320 avisos a menos em 23328 casos da grade, S0.3 segue avisando e nenhum bloqueio muda.

## Parecer
Aprovado. O ramo `atual` diferente da versão da cópia, em `ler_o_cache`, passa de `ok` a `erro`, que `avaliar_versao` já transforma no aviso "versão não conferida". Um silêncio vira aviso; nenhum bloqueio sai.

Os casos do brief da entrega:
- (a) Cache de outra versão com atraso: aviso no stderr, com rc e stdout iguais aos do cache em dia e sem a frase de bloqueio, em `pr`, `brief gerar`, `docs` e `entrega` (`test_cache_de_outra_versao_avisa_e_nao_bloqueia`).
- (b) Cache da mesma versão e em dia: silêncio (o mesmo teste e `test_sem_prova_positiva_nao_bloqueia`).
- (c) Duas cópias de estado, nas duas ordens: vale o bloqueio (`test_atraso_provado_na_outra_copia_bloqueia`).
- (d) No Forge o cache não é lido (`test_no_forge_o_cache_nao_e_lido`).
- V1.5: a sonda S0.3 (cache 0.51.0 e 0.52.0, cópia 0.50.0) saía `(None, '')` na base e sai com o aviso no head, como a linha V1.5 espera; em dia, segue o silêncio.

Nenhum caso que bloqueia passa a só avisar. Rodei `avaliar_versao` da base e do head, com `pr`, em 23328 combinações: dois caches (ausente, vazio, ilegível, `defasado` nos dois valores, `atual` e `ultima` em 7 valores) e a verificação ligada e desligada. Bloqueio para bloqueio: 1696. Silêncio para aviso: 4935. Aviso para aviso: 13879. Silêncio para silêncio: 2818. Nenhuma outra transição. A leitura confirma: em `GRAVIDADE_DO_CACHE`, `erro` só ganha de `ok`, então não encobre `correcao` nem `atrasada` da outra cópia.

O ruído declarado é aceitável e não bloqueia: é uma linha no stderr por comando, sem mudar rc nem stdout, e o hook `parecer` segue mudo. Duas ressalvas:
- O prazo do PR, "até o dia seguinte", só vale com rede: o doutor regrava o registro na primeira consulta que dá certo em outro dia, e a que falha mantém o antigo (`hooks/doutor.py:120-123`). Convém ajustar a frase no corpo do PR.
- A maior parte do ruído some com a A1, sem tocar o doutor. A linha seguinte da função já aceita `minha >= ultima` como em dia. O brief pediu a ordem atual, por isso vira cartão, não volta.

Checklist (skill `engineering-practices`):
- Escopo: só o ramo pedido muda; `defasado` falso de outra versão segue calado e a verificação desligada mantém o texto. O terceiro teste com valor esperado novo (`test_clone_l1_l2_l5_l6`) está declarado no PR e afirmava o mesmo silêncio.
- Regras: fragmento em `changelog.d/`, versão e `CHANGELOG.md` sem mudança, critério de reversão no corpo. `tests/config.json` não muda, e não há afrouxamento; o rótulo que a catraca pede é por tocar arquivo de controle, e é do dono.
- Legibilidade: o aviso diz as duas versões. O comentário cita o ataque e a etapa.
- Segurança: a avaliação de fundo é do `security-engineer` (`R-SEGURANCA`).
- Testes: o commit vermelho vem antes do código; os quatro mutantes declarados cobrem voltar a calar, bloquear, ignorar a verificação desligada e tirar a comparação.
- Tamanho (H1): `bin/forge-check` com 3 inserções e 2 remoções.

Verificado por mim, sem rerrodar a suíte:
- `python3 -m unittest tests.test_vd3_sem_marca tests.test_atualizar_tolera_correcao`: 45 testes, OK.
- `python3 -m unittest tests.test_forge -k cache`: 9 testes, OK.
- `bin/forge-mutante` da spec: não rodou aqui, a máquina estava acima do teto de carga (load1/nproc 1.00, teto 0.75; nada executado). Vale o job `mutação (specs do diff)` dessa spec, verde no CI do head.
- `gh pr checks 1659` no head: suíte 3.12 (partes 1 a 10), instalação, verificações longas, mutação, teto de pulados e `catraca (conferência)` verdes. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

- ci: f692b0a9dc30b74983b53452b9ecce303dc65884 verde
