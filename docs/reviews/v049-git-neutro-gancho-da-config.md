---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-git-neutro-gancho-da-config
commit: 3c8ede08dbaa7a7de2000e2426d6adce1b3cec62
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049-git-neutro-gancho-da-config (PR 1725, E1.3939)

## Parecer
Aprovado. A junção da `develop` não mudou o que o PR faz. Nenhum achado novo; A1 a A4 seguem fechados.

- ci: 3c8ede08dbaa7a7de2000e2426d6adce1b3cec62 verde

Fora dessa linha ficam a `bateria`, que espera os pareceres, e a catraca, vermelha pelos mesmos dois motivos de antes: `bin/forge-check` é arquivo protegido, e a contagem de pulos em `tests/` foi de 41 para 43. Os dois dependem do rótulo do dono.

Delta lido: `7d7fcac6a..3c8ede08d`, só o commit de junção com a `develop` em `9955b7436`.

- Conflito: um só, no MAPA de `bin/forge-testes`. A resolução guarda as linhas dos dois lados: `forge_pareceres` (com o teste novo) e `forge-enviar-pareceres`, da `develop`, e `forge_patch`, da branch. Nada além do conflito foi editado na junção.
- Diff do PR: fora o `bin/forge-testes`, o `git patch-id` contra a `develop` é o mesmo antes e depois da junção. No `bin/forge-testes`, o PR segue acrescentando a mesma linha.
- O que entrou da `develop`: dos arquivos do PR, ela só mudou `bin/forge-check` e `bin/forge-testes`. No `bin/forge-check`, os trechos são outros. O salvamento da área passou a usar as opções comuns do git (`GIT_NEUTRO`) e por isso recebe também a que este PR acrescenta, sem mudança de resultado: `tests.test_area_git_neutro` passa com os dois juntos.

afrouxamento real: não. A junção não tira regra, bloqueio nem asserção. Os pulos a mais vêm de um teste novo só, pulado onde o git é anterior ao 2.54.

Perguntas do brief:
- O teste que pode ser pulado: o `test_git_neutro` rodou na parte 10/10 deste commit, verde. A contagem de pulados não foi relida neste commit; no `05faae291` foi 0, e o teste e o código que ele exercita não mudaram desde então.
- Leituras do git: a junção não muda nenhuma das que este PR trata, e elas seguem no caminho protegido.

Provas:
- Local: `tests.test_git_neutro` e `tests.test_forge_patch`, 76 testes, OK, 1 pulado (git 2.53.0); `tests.test_area_git_neutro`, 6 testes, OK.
- `bin/forge-mutante --cobertura --base 9955b7436`: rc=0.
- `tests/catraca.py --base 9955b7436`: rc=1, só com os dois motivos acima.
- CI do commit revisado: dez partes da suíte, teto de pulados, instalação e mutação das quatro specs verdes.
