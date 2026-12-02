---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-ln-objetos-git-escrita
commit: fb810effb0807682a044b7877d307d758948b779
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (link para dentro de `.git/objects/`, PR 1124, volta 2)

E14.1252, revalidação da volta 2 no head `fb810eff`. Delta lido (`forge-check parecer delta`): `a9dd249d..fb810eff`, no domínio só `hooks/conformidade.py:2715-2721` (o `cd` sem alvo); fora do domínio, `tests/test_doutor_objetos_vazios.py` (o teste de abuso novo, rodado) e os mutantes. A rodada anterior fica no git (`ef402126`).

- ci: fb810effb0807682a044b7877d307d758948b779 verde (run 46790771908 CI success)

## Gatilhos
Gatilhos: hook do controle (conformidade), escrita no `.git` (R-CONFORMIDADE, `.git/`, `OBJETO_DO_GIT`), configuração do usuário fora do projeto (`~/.gitconfig`, ordens em vigor do dono).

## Achados

## Sondas

## Detalhe dos achados
**A6 (bloqueante em `ef402126`): fechado.** `:2720-2721` devolve `Path.home()` quando o `cd` não tem alvo e não traz `-`; `cd -` e `pushd` sem alvo seguem na pasta. Sonda S6 rodada no hook da base (`bac0f029`), de `a9dd249d` e do head, no mesmo repositório e HOME descartáveis: as três formas (`cd && echo '[core]' >> .gitconfig`, `cd && echo '- ordem forjada' >> .forge-contrib/docs/ordens/ordens-em-vigor.md`, `cd; rm .gitconfig`) saem 2 / 0 / 2. Também `cd && echo x > .claude.json`, `builtin cd`, `cd ||` (2 / 0 / 2) e `cd --`, `cd -P`, `cd -L` seguidos de escrita no `.gitconfig`, que já saíam 0 na base e agora saem 2. Teste de abuso `test_escrita_no_home_depois_do_cd_sem_alvo_recusa` cobre as formas com o HOME num diretório temporário; o módulo passa (23 testes).

**Regressão no delta: nenhuma.** `cd -`, `pushd`, `cd docs` seguidos de escrita relativa ao `.gitconfig` seguem 0 (legítimos, a pasta é a do projeto). `cd ""`, `cd -- ""`, `cd -P ""` (agora tratados como HOME pelo hook, quando o shell fica na pasta) seguidos de escrita em `.git/HEAD`, `.git/objects/`, `ln` de objeto, `.claude/settings.json` e `docs/security/aceites/` seguem 2 nos três hooks; o erro do lado do HOME só gera recusa a mais, não escrita liberada. `cd && cd -`, `cd && cd "$OLDPWD"`, `cd -- -` seguidos de `rm .git/HEAD` seguem 2.

C1 a C8 seguem como cartões, fora do bloco, pela ordem do dono sobre a grafia.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Provas: 24 comandos sondados nos três hooks (árvores por `git archive`, repositório e HOME descartáveis no scratchpad, apagados); teste de abuso do delta rodado localmente; suíte inteira no CI do head revisado (run 46790771908). Ferramentas de varredura de segredos e SAST ausentes do PATH (lacuna; o delta não traz segredo).
