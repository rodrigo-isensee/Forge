---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-git-neutro-gancho-da-config
commit: 3cde352f726017a47c0d87da5a8b40a9ad275ecb
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (E1.3900, PR 1725), volta

Gatilhos: arquivo de controle do Forge (`bin/forge-check`), execução de programa vindo da configuração da cópia lida.

afrouxamento real: não. O delta aceita só a pasta de submódulo ausente que o `status` já dá por limpa, sem conteúdo a conferir; a pasta ilegível e a preenchida seguem recusadas. Nenhuma regra, guarda ou asserção sai.

Os três achados anteriores fecharam, sem isenção nova. O veredito é reprovado por um motivo só: a condição nova do delta não tem mutante declarado, e a conferência da catraca falha por isso, além do rótulo.

## Achados
- A4 (bloqueante) bin/forge-check:12171 · a condição nova `next(itens, None) is None` não tem mutante declarado, e a catraca reprova por `R-QA`. O rótulo sozinho não a libera, porque o título não declara `R-QA`. Declare um mutante dessa condição numa das specs do PR, sem isenção (S3).

## Sondas
- S3 · bin/forge-mutante --cobertura --base 8eb3ce531f9901ec6368f898427d2dd02829c8f7 · espera: nenhuma linha "sem mutante" · obtido: sem mutante · bin/forge-check:12171 · next(itens, None) is None

## Detalhe dos achados
A4: sem caminho de ataque; é prova que falta numa guarda de controle. Severidade informativa, esforço P, dono: autor do PR. O mutante troca a condição da pasta vazia; os casos de `RepositorioAninhado` (`tests/test_git_neutro.py`) já exercitam a pasta vazia e a preenchida.

Catraca no head (run 51596425471), três linhas:
- `bin/forge-check` é arquivo protegido: espera o rótulo.
- Pulos em `tests/` de 41 para 43: espera o rótulo.
- `R-QA`, guarda sem mutante: é o A4 e pede conserto. No log a linha aparece como 12183, por causa do merge com a base.

Achados anteriores:
- A1: fechado. `bin/forge-check:13363` passa o texto por `sem_controle`; `tests.test_forge.SaidaSanitizada`, 8 testes, OK aqui.
- A2: fechado. `tests/test_git_neutro.py:287` usa `env_limpo()`; o teste que reprovava, `test_nenhum_modulo_roda_git_sem_o_ponto_unico`, OK aqui.
- A3: fechado. O fragmento cita só o `diff`, o `show` e o `log` entre commits.

Delta lido: `7653600c4..3cde352f7`. Em `pasta_sem_conteudo` (`bin/forge-check:12167`), só a pasta vazia ou inexistente passa; outro erro de leitura conta como não conferida. A pasta apagada à mão segue como mudança no `status`, com teste próprio.

Promessa do PR: o git de leitura ignora mais programas definidos na cópia lida, e o código faz isso.

Provas: `tests.test_git_neutro` local, 43 testes, OK, 1 pulado (git 2.53). CI do head: as dez partes da suíte, o teto de pulados e a mutação das quatro specs verdes; git 2.56.1 na parte 7.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática e testes locais em repositório descartável.
