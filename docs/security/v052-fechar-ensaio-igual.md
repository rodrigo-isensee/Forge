---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-ensaio-igual
commit: 6cc00526af997ba28486ebdb55431da21e70c4b7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.987 (PR 1991)

Aprovado, sem achados. O ensaio do fechamento passa a parar em mais dois pontos onde a rodada real para, e a busca que ele pede resolve a parada. Nenhuma recusa saiu.

Gatilhos: nenhum da lista fixa; revisão pedida porque `bin/forge-fechar` decide o que é mesclado e promovido.

- ci: 6cc00526af997ba28486ebdb55431da21e70c4b7 verde

## Achados

## Sondas

## Respostas às perguntas
1. **A localidade fixada vale em todo programa chamado?** Sim. A ordem do C é exportada antes de qualquer função e da leitura dos argumentos, e o `LC_ALL`, que a encobriria, sai do ambiente (`bin/forge-fechar:154-157`). Os pontos que já fixavam `LC_ALL=C` numa chamada seguem iguais.
2. **Ela muda o que uma conferência recusa?** Só para recusar mais: as faixas de letras e dígitos que validam sha, número, pedido e cartão deixam de aceitar caractere fora do ASCII, e o valor ASCII legítimo segue aceito. A língua das mensagens e a classe dos caracteres continuam as do usuário. A máscara do log dá, em qualquer localidade, o resultado que já dava em `C.utf8`; nas formas de credencial sondadas, com nome ASCII, nada mudou.
3. **Algum fechamento que hoje para passa a seguir?** Não achei nenhum. A conferência da worktree é a mesma função no ensaio e na rodada real, com as mesmas condições de antes na rodada real (`bin/forge-fechar:2678-2691`). A da versão também é uma só (`bin/forge-fechar:2245-2254`); na rodada real, roda no mesmo ponto do P1. O aviso de caminho protegido do ensaio só mudou de lugar: não decide o código de saída.
4. **A recusa do nome com `refs/` abre outro caminho?** Não. Ela é uma parada a mais, no `--ref` e no item de lote, antes de qualquer leitura do servidor; as recusas das branches do fluxo continuam antes dela (`bin/forge-fechar:375-376`, `419-421`).
5. **A busca pedida é segura e funciona?** Sim. Sem o refspec padrão, o comando leva o destino, que é só a referência remota local da mesma branch, e sai com escape para o shell (`bin/forge-fechar:2613-2619`). Com o refspec padrão, o texto é o de antes. O ensaio só imprime o comando; quem o roda é o usuário.

## Há afrouxamento real de controle?
**afrouxamento real: não.** As mudanças acrescentam paradas ou estreitam o que as faixas aceitam. Nenhuma recusa foi retirada, e as duas specs de mutantes antigas só acompanham as linhas que mudaram, sem perder mutante.

## Provas
- `tests.test_fechar_ensaio_igual`: 13 testes, `OK`, na cópia de revisão. Os mesmos testes com o `bin/forge-fechar` da base: 19 falhas, nos cinco consertos.
- Faixas em 11 caracteres fora do ASCII, no shell e em três programas chamados, em seis combinações de localidade: a versão anterior aceita parte deles em cinco combinações; a nova não aceita nenhum em nenhuma. O valor ASCII passa nas duas.
- Máscara do log com credenciais inventadas de nome ASCII, em três localidades: mesma saída nas duas versões.
- Suíte e mutação das três specs do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, as sondas acima em pasta descartável e os testes do diff. Suíte e mutação só no CI.
