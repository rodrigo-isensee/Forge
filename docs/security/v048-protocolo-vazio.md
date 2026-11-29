---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-protocolo-vazio
commit: d894238a451f6a43304117b662fabe7683cf7a29
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 995, volta 1, E14.284)

Delta lido (`forge-check parecer delta`): `7e09b1b8..d894238a`, no domínio `hooks/conformidade.py`, `docs/hooks.md` e `tests/test_conformidade_pareceres.py`; fora dele, conferidos por serem a prova do A3: `tests/mutantes/v048-protocolo-vazio.json`, `tests/mutantes/v0481-f1p2-c1b2-4.json` e `changelog.d/v048-protocolo-vazio.md`. A rodada anterior (head 7e09b1b8, reprovado) fica no git. Mitigações: M10.1 e M20.1 de `docs/security/ameacas/g2-parecer-status.md`.

## Gatilhos
Gatilhos: hook de controle (conformidade), execução de configuração da cópia, ADR 0003 item 2 (sem rede no hook).

## Achados anteriores
- A1 (bloqueante): corrigido. `hooks/conformidade.py:316` agora é `{"GIT_ALLOW_PROTOCOL": "", "GIT_NO_LAZY_FETCH": "1"}`, usado no `cat-file` da lista (`hooks/conformidade.py:2807-2808`). O `git()` de `bin/forge-check:606-607` tira os `GIT_*` herdados e aplica o `ambiente` depois, então a config da cópia não desliga a variável (ela só vem do ambiente). S1 refeita no head: com `GIT_NO_LAZY_FETCH=1`, marca ausente para `vcs=""` e `vcs=none` (o git avisa "lazy fetching disabled"); sem ela, `vcs=""` volta a criar a marca. S2 refeita: é o teste novo, que passa no head.
- A2 (recomendado): corrigido. `docs/hooks.md:77`, o comentário em `hooks/conformidade.py:309-315`, as docstrings e o fragmento descrevem o mecanismo efetivo (sem busca preguiçosa) e dizem que nenhum valor da lista do ambiente é vazio.
- A3 (recomendado): corrigido. `test_alias_do_helper_nao_roda_no_clone_parcial` (`tests/test_conformidade_pareceres.py:540-553`) cobre o alias com `vcs=""` e com `vcs=none`, sem helper no PATH. O caso de nome livre (S9) segue em `test_transporte_de_nome_livre_nao_roda_no_clone_parcial`. O mutante `C1B2-PROTOCOLO-VAZIO-M1` tira o `GIT_NO_LAZY_FETCH`. Rodei esse mutante numa cópia temporária: o teste novo falha no subcaso `vcs=''` ("o hook rodou o alias.remote- da cópia"), então o mutante morre. Sem o mutante, os três testes passam (3 testes, OK).

M10.1 e M20.1: a trava do parecer de item continua barrando o caso legítimo; os testes irmãos passam no head.

## Segunda camada (git sem `GIT_NO_LAZY_FETCH`): vira cartão, não bloqueia
Pergunta do brief. O git ignora a variável sem avisar nas versões anteriores à leva de correções de segurança de maio de 2024. Ela existe a partir de 2.39.4, 2.40.2, 2.41.1, 2.42.2, 2.43.4, 2.44.1 e 2.45.1, e nos pacotes de distribuição que trouxeram o backport, como o 2.43.0-1ubuntu7.3 desta estação, em que a sonda S1 mostra o aviso. O Forge não declara versão mínima do git: só "2.38 ou mais" para o `merge-tree` em `bin/forge-fechar:1098`. Na faixa de 2.38 até antes dessas versões, o vetor do A1 volta.

Não bloqueia, por três motivos:
1. O ataque exige duas condições juntas: um git anterior a maio de 2024 sem backport e um agente que escreve a config da própria cópia.
2. Esse git já carrega execução de código publicada e corrigida na mesma leva (clone local e hooks por link). Ali o hook não é a fronteira mais fraca.
3. A estação e o CI rodam versões com a variável.

Cartão proposto, com dono `devops-engineer` e o hook com o autor:
- conferir a versão mínima do git em `scripts/preparar-estacao.sh`, recusando git sem `GIT_NO_LAZY_FETCH`;
- ou, no hook, falhar fechado: com `extensions.partialClone` na config da cópia, não rodar o `cat-file` e tratar a lista como presente. Ler a config não executa nada.

Esforço: P.

## Riscos aceitos e ferramentas
Sem risco aceito. CI do head d894238a: run 46246762767, `gh pr checks` com rc=0, com bateria, catraca, instalação e as cinco partes da suíte verdes. Ferramentas: git 2.43.0 local e a biblioteca padrão. As sondas rodaram só em pastas temporárias, sem rede. Não usei varredor de segredos nem de workflow, porque o delta não toca segredo nem workflow.
