---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-brief-seguranca-sem-codigo
commit: e48bdef3e23460d51bc2d37e2b52092ce6c02d60
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, item I-054 (E900.2021, PR 2126)

## Achados
- A1 (recomendado) bin/forge-check:6468 · o título da lista "De outro papel" diz que o hook não deixa gravar; no achado de código à segurança quem impede é o limite do papel. O motivo da linha está certo; troque o título por "este papel não grava o arquivo"
- A2 (recomendado) bin/forge-check:11024 · sem a linha `- arquivos:`, o arquivo só citado para leitura é recusado e a mensagem não diz a saída; acrescente a ela "ou declare em `- arquivos:` só o que este papel grava"

## Sondas
- S1 · 1872 respostas da base e do head: 12 papéis, 12 caminhos, 6 tipos de brief, com e sem a linha de arquivos, e a volta gerada · espera: só a segurança muda, e só para recusado · obtido: 20 mudaram, todas da segurança, todas de aceito para recusado
- S2 · brief de código à segurança com `.githooks/pre-push`, `.github/workflows/ci.yml` e `tests/catraca.py` · espera: a mensagem do hook · obtido: a do hook nos três, igual à da base
- S3 · brief de código à segurança com `docs/security/x.md` e `tests/test_oraculo_x.py` · espera: ok · obtido: ok nos dois

## Parecer
Aprovado, sem bloqueante, com dois recomendados. Li o diff inteiro contra a base `bfc26bda4011fd0be267f880bddc01cf1aea3422` e, à parte, o que mudou desde `22b46e7d5f1109a0a75913c83479495bd08f8cf8`.

- ci: e48bdef3e23460d51bc2d37e2b52092ce6c02d60 verde

Pedido: o brief de código ou de volta que declara à segurança código de produção ou workflow reprova com o motivo e a quem passar. A pasta de pareceres dela, o teste-oráculo e o brief de review seguem aprovados (S1, S3).

Pontos da volta 1, conferidos no código:
- A spec antiga saiu do diff: `tests/mutantes/v0433-integracao-4.json` é igual à da base, e a linha da chamada da `conferir_escrita` também. O tipo do brief chega pelas seções.
- O achado de código ou workflow sai do trabalho da segurança e vai à lista "De outro papel", com o motivo. O achado do que ela grava fica com ela.
- Onde o hook já barra, a mensagem é a dele (S2).

A entrada `Tipo` posta nas seções é local à `conferir_brief`: o dicionário nasce a cada chamada, e as conferências que vêm depois leem só seções pelo nome. Não muda outra resposta (S1).

Testes: `tests.test_brief_seguranca_sem_codigo`, `tests.test_forge_check_volta` e `tests.test_brief_volta_do_autor`, 32 testes verdes na cópia. Mutantes: 17 de 17 morreram, pelo registro do CI (jobs 165069885133 e 165069885237). Suíte completa e mutação não rodaram aqui.

Os dois recomendados são de texto e não pedem volta.

Afrouxamento real: não. O diff só acrescenta uma recusa; nenhuma recusa, limite ou teste saiu (S1). O rótulo da catraca é pedido porque o arquivo é protegido.
