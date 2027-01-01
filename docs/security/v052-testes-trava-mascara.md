---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-trava-mascara
commit: 7c6d4794860fd4dc400f9c5a3694f16d336e89b4
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: v052, testes da trava, do locale e da máscara do fechamento (E900.1601, PR 2073)

**Veredito:** aprovado, sem achado aberto. O A1 da 1.ª rodada está fechado, e o conserto não trouxe defeito novo.

- afrouxamento real: não. Nada em `bin/`, `hooks/`, `.github/` nem `tests/config.json` mudou, e as conferências novas são iguais ou mais exigentes.
- ci: 7c6d4794860fd4dc400f9c5a3694f16d336e89b4 verde

Gatilhos: nenhum da lista da R-SEGURANCA; o parecer foi pedido porque os testes cobrem a máscara de segredo do log.

## 1.ª rodada (head 002720d5574abcac478bef870946423c07fe64c3)
Aprovado, com a recomendação A1. Sondas S1 a S7, refeitas só onde o delta toca.
- **Valor com forma de token:** nenhum entrou. No teste, prefixo e valor são montados em partes, e o valor é curto.
- **Trava:** provada. Com o estado desconhecido, o fechamento para e a trava fica no lugar.
- **Locale ausente:** com `CI` definido, o teste reprova em vez de ficar verde sem provar.
- **A1 (recomendado, severidade baixa):** o teste provava que a regra dos prefixos existe, mas não que o valor inteiro sai mascarado. Não havia vazamento: a regra em vigor mascara o valor inteiro.

## Revalidação (delta até 7c6d4794860fd4dc400f9c5a3694f16d336e89b4)
**A1: fechado.** Em `tests/test_fechar.py:1317`, o valor tem maiúscula, minúscula, sublinhado e dígito, e o teste confere no log a sequência exata dos seis prefixos seguidos de `***`, até o fim da linha. Quatro mutantes novos na spec guardam isso, e o check de mutação do CI passou com eles.

O resto do delta:
- **`tests/apoio_locale.py:23`:** a conferência passa a levar o `LOCPATH`, que o script sob teste herda. Assim, um locale instalado mas escondido também reprova no CI (S9). Nenhum caso que antes reprovava passou a ser aceito.
- **`tests/test_fechar_git_neutro.py:196`:** o teste do contador herdado ganha a mesma exigência de locale.
- **`tests/test_fechar_trava_pr.py:354`:** o teste do locale presente compara com o casamento medido no bash, e não mais com a lista de locales. É a propriedade de que a guarda depende; no CI, o mutante que troca esse casamento segue coberto.
- **Mensagem de erro:** a instrução nova só cita o nome do locale fixado no teste. Não expõe ambiente nem segredo.

Limite conhecido, sem achado: o valor do teste tem 12 caracteres, então uma regra futura com teto de 12 ou mais ainda passaria. Alongar o valor o aproximaria da forma de um token de verdade, e não há caminho de ataque hoje.

## Sondas
- S8 · só a expressão da máscara, com a entrada e a conferência do teste novo, em 7 variantes que cobrem parte do valor (sem maiúscula, minúscula, `_` ou dígito; 1, 4 ou até 11 caracteres) · espera: cai nas 7, e passa sem mutante · obtido: cai nas 7, e passa sem mutante
- S9 · `CI=true` e `LOCPATH` numa pasta vazia, no teste do contador herdado · espera: reprova com o que fazer · obtido: FAIL com a mensagem nova; sem o `LOCPATH`, verde
- S10 · formas de token e de chave no diff inteiro desde a base, só contagem · espera: 0 · obtido: 0

## CI e testes
No head revisado, as 10 partes da suíte, a instalação, a catraca e a mutação da spec do diff terminaram verdes; pendente só o status que espera parecer. Aqui rodaram os 5 testes que o delta toca, verdes, e as sondas acima. Os mutantes da spec não rodaram aqui: a ferramenta recusou duas vezes por carga da máquina. Para eles, a prova é o check do CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do diff, busca por expressões e sondas locais. Lacuna: não há scanner de segredo no PATH desta máquina; a busca por expressões ficou no lugar dele.
